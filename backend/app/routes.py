"""The API. Every route is one game action: it runs through `Runner.run` (lock, catch-up, rule, save) and answers
`{state, events}`. Rule errors are 422 with the message in `detail`, unknown ids are 404, and an action that no
longer applies (already done, not enough Drachmae) is 409."""

import hmac
import uuid
from datetime import date, datetime

from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy import delete
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.auth import current_user_id
from app.avatar import process_avatar
from app.config import Settings, get_settings
from app.db import get_db
from app.game.day import day_end_locked, next_day_end_at
from app.game.levels import overall_progress
from app.game.potions import buy_potion, consume_potion, create_potion, delete_potion, edit_potion, find_potion
from app.game.profile import (
    add_domain,
    cancel_domain_change,
    pending_change,
    schedule_delete_domain,
    set_day_end,
    set_domain_weight,
    update_player,
)
from app.game.quests import complete_daily
from app.game.special import (
    abandon_special,
    accept_special,
    complete_special,
    create_daily,
    create_special,
    edit_special,
)
from app.models import Player, PushSubscription
from app.push import Pusher, get_pusher
from app.schemas import (
    AckIn,
    AvatarIn,
    DailyIn,
    DayEndIn,
    DeleteAccountIn,
    DomainNameIn,
    OnboardingIn,
    PotionIn,
    ProfileIn,
    PushEndpointIn,
    PushSubscribeIn,
    SettingsIn,
    SpecialIn,
    TitleIn,
    WeightIn,
)
from app.service import (
    AuthAdmin,
    AuthAdminError,
    Ctx,
    Runner,
    get_auth_admin,
    get_clock,
    get_rand,
    get_runner,
    log_standing_change,
    new_uuid,
    parse_id,
)
from app.tick import run_tick

router = APIRouter()
# No sign-in: the scheduler calls these with a shared secret.
internal = APIRouter()

GENDERS = ("Male", "Female", "Transgender")
AVATAR_PRESETS = tuple(str(i) for i in range(1, 8))
MIN_YEAR = 1900


def _find(items: list[dict], item_id: str) -> dict:
    found = next((x for x in items if x["id"] == item_id), None)
    if found is None:
        raise HTTPException(404, "Not found")
    return found


def _conflict(message: str) -> HTTPException:
    return HTTPException(409, message)


def _new(_prefix: str = "") -> str:
    return new_uuid()


def _norm(raw: str) -> str:
    """A client id as the canonical uuid text (so upper-case ids match). Anything else is left to the rule to refuse."""
    try:
        return str(uuid.UUID(raw))
    except ValueError:
        return raw


def _identity(body, c: Ctx) -> dict:
    """The identity fields as the rules expect them (weight and height as text, like the form)."""
    if body.gender not in GENDERS:
        raise HTTPException(422, "Choose a gender")
    try:
        dob = date.fromisoformat(body.dateOfBirth)
    except ValueError:
        raise HTTPException(422, "Enter a valid date of birth") from None
    today = datetime.fromtimestamp(c.now / 1000, c.tz).date()
    if dob > today or dob.year < MIN_YEAR:
        raise HTTPException(422, "Enter a valid date of birth")
    return {
        "nickname": body.nickname,
        "realName": body.realName,
        "dateOfBirth": body.dateOfBirth,
        "gender": body.gender,
        "weight": str(body.weightKg),
        "height": str(body.heightCm),
    }


# ----------------------------------------------------------------------------------------------- state


@router.get("/state")
def get_state(r: Runner = Depends(get_runner)) -> dict:
    """The full GameState after ending any days that passed. `events` holds the level / rank overlays those days
    caused (the Daily Reports themselves are in `state.pendingReports`)."""
    return r.run(lambda g, c: {"state": g})


@router.post("/onboarding", status_code=201)
def onboarding(body: OnboardingIn, r: Runner = Depends(get_runner)) -> dict:
    image = None
    if body.avatarId == "up":
        if not body.avatarImage:
            raise HTTPException(422, "Upload a photo or choose an avatar")
        image = process_avatar(body.avatarImage)
    elif body.avatarId not in AVATAR_PRESETS:
        raise HTTPException(422, "Choose an avatar")

    names: list[str] = []
    for d in body.domains:
        n = d.name.strip()[:20]
        if not n:
            raise HTTPException(422, "Enter a name for every domain")
        if n.lower() in (x.lower() for x in names):
            raise HTTPException(422, "Domain names must be different")
        names.append(n)

    def act(g: dict, c: Ctx) -> dict:
        if g["onboarded"]:
            raise _conflict("Already onboarded")
        res = update_player(g, _identity(body, c), {"avatarId": body.avatarId})
        if res.get("error"):
            return res
        domains = [
            {"id": new_uuid(), "name": n, "weight": d.weight, "level": 1, "xp": 0}
            for n, d in zip(names, body.domains, strict=True)
        ]
        if image is not None:
            c.player.avatar_image = image
        state = {
            **res["state"],
            "onboarded": True,
            "domains": domains,
            "dayStart": overall_progress(domains),
            "dayEndsAt": next_day_end_at(c.now, g["settings"]["dayEnd"], c.tz),
        }
        return {"state": state}

    if body.timezone:
        r.tz_header = r.tz_header or body.timezone
    return r.run(act)


# ----------------------------------------------------------------------------------------------- daily quests


@router.post("/dailies", status_code=201)
def add_daily(body: DailyIn, r: Runner = Depends(get_runner)) -> dict:
    data = {"name": body.name, "domainId": _norm(body.domainId), "rank": body.rank}
    return r.run(lambda g, c: create_daily(g, data, _new))


@router.post("/dailies/{quest_id}/complete")
def finish_daily(quest_id: str, r: Runner = Depends(get_runner)) -> dict:
    qid = parse_id(quest_id)

    def act(g: dict, c: Ctx) -> dict:
        q = _find(g["dailyQuests"], qid)
        if q["done"]:
            raise _conflict("Already completed today")
        if q.get("startsTomorrow"):
            raise _conflict("This quest starts tomorrow")
        return complete_daily(g, qid, c.now)

    return r.run(act)


# ----------------------------------------------------------------------------------------------- special quests


def _special_data(body: SpecialIn) -> dict:
    return {
        "name": body.name,
        "domainId": _norm(body.domainId),
        "rank": body.rank,
        "days": body.days,
        "note": body.note,
    }


@router.post("/specials", status_code=201)
def add_special(body: SpecialIn, r: Runner = Depends(get_runner)) -> dict:
    return r.run(lambda g, c: create_special(g, _special_data(body), _new))


@router.patch("/specials/{quest_id}")
def change_special(quest_id: str, body: SpecialIn, r: Runner = Depends(get_runner)) -> dict:
    qid = parse_id(quest_id)

    def act(g: dict, c: Ctx) -> dict:
        if _find(g["specialQuests"], qid)["status"] != "inactive":
            raise _conflict("Only saved quests can be edited")
        return edit_special(g, qid, _special_data(body))

    return r.run(act)


def _special_in_status(g: dict, qid: str, status: str, message: str) -> dict:
    q = _find(g["specialQuests"], qid)
    if q["status"] != status:
        raise _conflict(message)
    return q


@router.post("/specials/{quest_id}/accept")
def start_special(quest_id: str, r: Runner = Depends(get_runner)) -> dict:
    qid = parse_id(quest_id)

    def act(g: dict, c: Ctx) -> dict:
        _special_in_status(g, qid, "inactive", "This quest was already accepted")
        return {"state": accept_special(g, qid, c.now)}

    return r.run(act)


@router.post("/specials/{quest_id}/abandon")
def give_up_special(quest_id: str, r: Runner = Depends(get_runner)) -> dict:
    qid = parse_id(quest_id)

    def act(g: dict, c: Ctx) -> dict:
        _special_in_status(g, qid, "active", "Only an active quest can be abandoned")
        return abandon_special(g, qid, c.now)

    return r.run(act)


@router.post("/specials/{quest_id}/complete")
def finish_special(quest_id: str, r: Runner = Depends(get_runner)) -> dict:
    qid = parse_id(quest_id)

    def act(g: dict, c: Ctx) -> dict:
        _special_in_status(g, qid, "active", "Only an active quest can be completed")
        return complete_special(g, qid, c.now, c.rand)

    return r.run(act)


# ----------------------------------------------------------------------------------------------- potions


@router.post("/potions", status_code=201)
def add_potion(body: PotionIn, r: Runner = Depends(get_runner)) -> dict:
    data = body.model_dump()

    def act(g: dict, c: Ctx) -> dict:
        res = create_potion(g, data, new_uuid)
        return {**res, "created": res.get("potion")}

    return r.run(act)


@router.patch("/potions/{potion_id}")
def change_potion(potion_id: str, body: PotionIn, r: Runner = Depends(get_runner)) -> dict:
    pid = parse_id(potion_id)

    def act(g: dict, c: Ctx) -> dict:
        _find(g["potions"], pid)
        res = edit_potion(g, pid, body.model_dump())
        return {**res, "created": res.get("potion")}

    return r.run(act)


@router.delete("/potions/{potion_id}")
def remove_potion(potion_id: str, r: Runner = Depends(get_runner)) -> dict:
    pid = parse_id(potion_id)

    def act(g: dict, c: Ctx) -> dict:
        _find(g["potions"], pid)
        return {"state": delete_potion(g, pid)}

    return r.run(act)


@router.post("/potions/{potion_id}/buy")
def buy(potion_id: str, r: Runner = Depends(get_runner)) -> dict:
    pid = parse_id(potion_id)

    def act(g: dict, c: Ctx) -> dict:
        p = _find(g["potions"], pid)
        if g["drachmae"] < p["price"]:
            raise _conflict("Not enough Drachmae")
        return buy_potion(g, pid)

    return r.run(act)


@router.post("/potions/{potion_id}/use")
def use(potion_id: str, r: Runner = Depends(get_runner)) -> dict:
    pid = parse_id(potion_id)

    def act(g: dict, c: Ctx) -> dict:
        p = find_potion(g, pid)
        if p is None:
            raise HTTPException(404, "Not found")
        if g["inventory"].get(pid, 0) < 1:
            raise _conflict("You have none left")
        return consume_potion(g, pid)

    return r.run(act)


# ----------------------------------------------------------------------------------------------- profile


@router.patch("/profile")
def edit_profile(body: ProfileIn, r: Runner = Depends(get_runner)) -> dict:
    def act(g: dict, c: Ctx) -> dict:
        avatar = None
        if body.avatarId is not None:
            if body.avatarId == "up":
                if g["player"]["avatarId"] != "up":
                    raise HTTPException(422, "Upload a photo first")
            elif body.avatarId not in AVATAR_PRESETS:
                raise HTTPException(422, "Choose an avatar")
            avatar = {"avatarId": body.avatarId}
        return update_player(g, _identity(body, c), avatar)

    return r.run(act)


@router.post("/avatar")
def upload_avatar(body: AvatarIn, r: Runner = Depends(get_runner)) -> dict:
    image = process_avatar(body.image)

    def act(g: dict, c: Ctx) -> dict:
        c.player.avatar_image = image
        return {"state": {**g, "player": {**g["player"], "avatarId": "up"}}}

    return r.run(act)


@router.put("/settings")
def put_settings(body: SettingsIn, r: Runner = Depends(get_runner)) -> dict:
    def act(g: dict, c: Ctx) -> dict:
        s = {**g["settings"], "questReminders": body.questReminders, "warnings": body.warnings}
        return {"state": {**g, "settings": s}}

    return r.run(act)


@router.put("/settings/day-end")
def put_day_end(body: DayEndIn, r: Runner = Depends(get_runner)) -> dict:
    def act(g: dict, c: Ctx) -> dict:
        if day_end_locked(g, c.now):
            raise _conflict("Locked in the last hour of the day")
        return set_day_end(g, body.dayEnd, c.now)

    return r.run(act)


@router.put("/title")
def equip_title(body: TitleIn, r: Runner = Depends(get_runner)) -> dict:
    """Show one earned title under the nickname (null shows none)."""

    def act(g: dict, c: Ctx) -> dict:
        if body.key is not None and not any(t["key"] == body.key for t in g["titles"]):
            raise _conflict("You have not earned that title")
        return {"state": {**g, "equippedTitle": body.key}}

    return r.run(act)


@router.post("/guide/seen")
def guide_seen(r: Runner = Depends(get_runner)) -> dict:
    """The player closed the first-visit guide (finished or skipped). Safe to call twice."""

    def act(g: dict, c: Ctx) -> dict:
        return {"state": {**g, "guideSeen": True}}

    return r.run(act)


# ------------------------------------------------------------------------------------------- push notifications


@router.get("/push/key")
def push_key(_user: uuid.UUID = Depends(current_user_id), settings: Settings = Depends(get_settings)) -> dict:
    """The public VAPID key the browser needs to subscribe. Empty when push is not set up on this server."""
    return {"key": settings.vapid_public_key if settings.vapid_private_key else ""}


@router.post("/push/subscribe", status_code=201)
def push_subscribe(body: PushSubscribeIn, r: Runner = Depends(get_runner)) -> dict:
    def act(g: dict, c: Ctx) -> dict:
        stmt = pg_insert(PushSubscription).values(
            player_id=c.player.id, endpoint=body.endpoint, p256dh=body.keys.p256dh, auth=body.keys.auth
        )
        # a browser that signs in as someone else takes its subscription with it
        c.db.execute(
            stmt.on_conflict_do_update(
                index_elements=["endpoint"],
                set_={"player_id": c.player.id, "p256dh": body.keys.p256dh, "auth": body.keys.auth},
            )
        )
        return {"state": g}

    return r.run(act)


@router.delete("/push/subscribe")
def push_unsubscribe(body: PushEndpointIn, r: Runner = Depends(get_runner)) -> dict:
    def act(g: dict, c: Ctx) -> dict:
        c.db.execute(
            delete(PushSubscription).where(
                PushSubscription.player_id == c.player.id, PushSubscription.endpoint == body.endpoint
            )
        )
        return {"state": g}

    return r.run(act)


@internal.post("/internal/tick")
def tick(
    x_tick_secret: str | None = Header(default=None),
    settings: Settings = Depends(get_settings),
    db: Session = Depends(get_db),
    clock=Depends(get_clock),
    rand=Depends(get_rand),
    pusher: Pusher = Depends(get_pusher),
) -> dict:
    """Called every 5 minutes by the scheduler (Supabase pg_cron): end due days, expire specials, check titles,
    send due pushes."""
    if not settings.tick_secret:
        raise HTTPException(503, "The scheduler is not set up on this server")
    if not x_tick_secret or not hmac.compare_digest(x_tick_secret.encode(), settings.tick_secret.encode()):
        raise HTTPException(401, "Wrong secret")
    return run_tick(db, clock, rand, pusher)


@router.post("/reports/ack")
def ack_report(body: AckIn | None = None, r: Runner = Depends(get_runner)) -> dict:
    """Close a Daily Report the player has seen. Naming the report (`endedAt`) makes a double tap harmless."""
    ended = body.endedAt if body else None

    def act(g: dict, c: Ctx) -> dict:
        reports = g["pendingReports"]
        if ended is None:
            rest = reports[1:]
        else:
            rest = [x for x in reports if x["endedAt"] != ended]
        return {"state": {**g, "pendingReports": rest}}

    return r.run(act)


# ----------------------------------------------------------------------------------------------- domains


@router.post("/domains", status_code=201)
def new_domain(body: DomainNameIn, r: Runner = Depends(get_runner)) -> dict:
    def act(g: dict, c: Ctx) -> dict:
        res = add_domain(g, body.name, new_uuid)
        if res.get("error"):
            return res
        # A new domain starts at level 1 and counts at once, so it can lower the overall level and rank.
        change = log_standing_change(g, res["state"]["domains"], c.now)
        return {"state": {**res["state"], "rankHistory": change["rankHistory"]}, "events": change["events"]}

    return r.run(act)


@router.patch("/domains/{domain_id}")
def reweigh_domain(domain_id: str, body: WeightIn, r: Runner = Depends(get_runner)) -> dict:
    did = parse_id(domain_id)

    def act(g: dict, c: Ctx) -> dict:
        _find(g["domains"], did)
        ch = pending_change(g, did)
        if ch and ch["kind"] == "delete":
            raise _conflict("This domain is scheduled for deletion")
        # scheduled for the next day end, never instant
        return {"state": set_domain_weight(g, did, body.weight)}

    return r.run(act)


@router.delete("/domains/{domain_id}")
def remove_domain(domain_id: str, r: Runner = Depends(get_runner)) -> dict:
    did = parse_id(domain_id)

    def act(g: dict, c: Ctx) -> dict:
        _find(g["domains"], did)
        return schedule_delete_domain(g, did)

    return r.run(act)


@router.delete("/domains/{domain_id}/schedule")
def cancel_change(domain_id: str, r: Runner = Depends(get_runner)) -> dict:
    did = parse_id(domain_id)

    def act(g: dict, c: Ctx) -> dict:
        _find(g["domains"], did)
        return {"state": cancel_domain_change(g, did)}

    return r.run(act)


# ----------------------------------------------------------------------------------------------- account


@router.get("/export")
def export_data(r: Runner = Depends(get_runner)) -> JSONResponse:
    """Everything the account holds, as a download. Also records the time of the backup."""

    def act(g: dict, c: Ctx) -> dict:
        return {"state": {**g, "settings": {**g["settings"], "lastBackupAt": c.now}}}

    g = r.run(act)["state"]
    stamp = datetime.fromtimestamp(g["now"] / 1000).astimezone()
    body = {
        "app": "LevelUp",
        "version": "0.2",
        "exportedAt": stamp.isoformat(),
        "player": g["player"],
        "settings": g["settings"],
        "drachmae": g["drachmae"],
        "domains": g["domains"],
        "pendingDomainChanges": g["pendingDomainChanges"],
        "dailyQuests": g["dailyQuests"],
        "specialQuests": g["specialQuests"],
        "potions": g["potions"],
        "retired": g["retired"],
        "inventory": g["inventory"],
        "history": {"days": g["days"], "xpLog": g["xpLog"], "rankHistory": g["rankHistory"]},
    }
    name = f"levelup-backup-{stamp.date().isoformat()}.json"
    return JSONResponse(body, headers={"Content-Disposition": f'attachment; filename="{name}"'})


@router.delete("/account")
def delete_account(
    body: DeleteAccountIn,
    user_id: uuid.UUID = Depends(current_user_id),
    db: Session = Depends(get_db),
    admin: AuthAdmin = Depends(get_auth_admin),
) -> dict:
    """Delete everything: the player's rows (all the rest follows by cascade), then the sign-in account.
    Safe to repeat if the second step failed."""
    if body.confirm != "DELETE":
        raise HTTPException(422, 'Type "DELETE" to confirm')
    if not admin.configured:
        raise HTTPException(503, "Account deletion is not set up on this server")
    db.execute(delete(Player).where(Player.id == user_id))
    db.commit()
    try:
        admin.delete_user(user_id)
    except AuthAdminError:
        raise HTTPException(
            502, "Your data is deleted, but the sign-in account could not be removed. Try again in a moment."
        ) from None
    return {"deleted": True}
