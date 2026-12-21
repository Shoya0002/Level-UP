"""Database tables. Mirrors GameState in src/lib/game/types.ts; rules are in backend-logic.md.

Every row belongs to a player and is deleted with it (ON DELETE CASCADE). Rows tied to a domain are deleted
with that domain too, which is how "deleting a domain wipes its history" is enforced.
"""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    BigInteger,
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    LargeBinary,
    Numeric,
    SmallInteger,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base

ALL_RANKS = "('E','D','C','B','A','S')"
DAILY_RANKS = "('E','D','C')"


def _player_fk() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), ForeignKey("players.id", ondelete="CASCADE"), index=True)


def _uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


def _created() -> Mapped[datetime]:
    return mapped_column(DateTime(timezone=True), server_default=func.now())


class Player(Base):
    """One row per Supabase auth user (id = the token's `sub`)."""

    __tablename__ = "players"
    __table_args__ = (
        CheckConstraint("drachmae >= 0", name="drachmae_not_negative"),
        CheckConstraint("char_length(nickname) <= 15", name="nickname_max_15"),
        CheckConstraint("day_end ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'", name="day_end_hhmm"),
        CheckConstraint(
            "next_day_end IS NULL OR next_day_end ~ '^([01][0-9]|2[0-3]):[0-5][0-9]$'", name="next_day_end_hhmm"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True)
    created_at: Mapped[datetime] = _created()
    onboarded: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")

    # Identity (onboarding / Profile)
    nickname: Mapped[str] = mapped_column(String(15), default="", server_default="")
    real_name: Mapped[str] = mapped_column(Text, default="", server_default="")
    date_of_birth: Mapped[date | None] = mapped_column(Date)
    gender: Mapped[str] = mapped_column(Text, default="", server_default="")
    weight_kg: Mapped[float | None] = mapped_column(Numeric(5, 1))
    height_cm: Mapped[float | None] = mapped_column(Numeric(5, 1))
    avatar_id: Mapped[str] = mapped_column(Text, default="", server_default="")
    # The uploaded avatar (re-encoded 256x256 WebP, a few KB), when avatar_id is "up"
    avatar_image: Mapped[bytes | None] = mapped_column(LargeBinary)
    equipped_title: Mapped[str | None] = mapped_column(Text)
    # The player has seen (or skipped) the first-visit System Guide on Home
    guide_seen: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")

    drachmae: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    # The main level's own XP pool (quests add to it, scaled by their domain's weight)
    main_level: Mapped[int] = mapped_column(Integer, default=1, server_default="1")
    main_xp: Mapped[int] = mapped_column(Integer, default=0, server_default="0")

    # Day clock. Timezone comes from the browser (IANA name); day_end is local "HH:MM".
    timezone: Mapped[str] = mapped_column(Text, default="UTC", server_default="UTC")
    day_end: Mapped[str] = mapped_column(String(5), default="00:00", server_default="00:00")
    next_day_end: Mapped[str | None] = mapped_column(String(5))
    day_ends_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    # Main level standing at the start of the current day: {"level", "xp", "need"}
    day_start: Mapped[dict | None] = mapped_column(JSONB)

    # Settings
    quest_reminders: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    warnings: Mapped[bool] = mapped_column(Boolean, default=True, server_default="true")
    last_backup_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    domains: Mapped[list["Domain"]] = relationship(
        back_populates="player", cascade="all, delete-orphan", passive_deletes=True, order_by="Domain.position"
    )


class Domain(Base):
    __tablename__ = "domains"
    __table_args__ = (
        CheckConstraint("weight BETWEEN 1 AND 10", name="weight_1_10"),
        CheckConstraint("level BETWEEN 1 AND 100", name="level_1_100"),
        CheckConstraint("xp >= 0", name="xp_not_negative"),
    )

    id: Mapped[uuid.UUID] = _uuid_pk()
    player_id: Mapped[uuid.UUID] = _player_fk()
    name: Mapped[str] = mapped_column(Text)
    weight: Mapped[int] = mapped_column(SmallInteger)
    level: Mapped[int] = mapped_column(SmallInteger, default=1, server_default="1")
    # XP inside the current level
    xp: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    position: Mapped[int] = mapped_column(Integer, default=0, server_default="0")
    created_at: Mapped[datetime] = _created()

    player: Mapped[Player] = relationship(back_populates="domains")


class DailyQuest(Base):
    __tablename__ = "daily_quests"
    __table_args__ = (CheckConstraint(f"rank IN {DAILY_RANKS}", name="daily_rank"),)

    id: Mapped[uuid.UUID] = _uuid_pk()
    player_id: Mapped[uuid.UUID] = _player_fk()
    domain_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("domains.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(Text)
    rank: Mapped[str] = mapped_column(String(1))
    done: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    # Created today: counts from the next day (cleared at day end)
    starts_tomorrow: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    created_at: Mapped[datetime] = _created()


class SpecialQuest(Base):
    __tablename__ = "special_quests"
    __table_args__ = (
        CheckConstraint(f"rank IN {ALL_RANKS}", name="special_rank"),
        CheckConstraint(
            "status IN ('inactive','active','overdue','completed','failed','abandoned')", name="special_status"
        ),
        CheckConstraint("duration_days IN (1,3,7,14,30)", name="special_duration"),
    )

    id: Mapped[uuid.UUID] = _uuid_pk()
    player_id: Mapped[uuid.UUID] = _player_fk()
    domain_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("domains.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(Text)
    rank: Mapped[str] = mapped_column(String(1))
    note: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(10), default="inactive", server_default="inactive")
    duration_days: Mapped[int] = mapped_column(SmallInteger)
    deadline_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # Drachmae the chest paid (history)
    reward: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = _created()


class Potion(Base):
    __tablename__ = "potions"
    __table_args__ = (
        CheckConstraint(f"rank IN {ALL_RANKS}", name="potion_rank"),
        CheckConstraint("price > 0", name="price_positive"),
    )

    id: Mapped[uuid.UUID] = _uuid_pk()
    player_id: Mapped[uuid.UUID] = _player_fk()
    name: Mapped[str] = mapped_column(Text)
    rank: Mapped[str] = mapped_column(String(1))
    category: Mapped[str] = mapped_column(Text)
    effect: Mapped[str] = mapped_column(Text, default="", server_default="")
    rule: Mapped[str] = mapped_column(Text, default="", server_default="")
    price: Mapped[int] = mapped_column(Integer)
    # Listing removed from the Market while copies are still owned (they stay usable)
    retired: Mapped[bool] = mapped_column(Boolean, default=False, server_default="false")
    created_at: Mapped[datetime] = _created()


class InventoryItem(Base):
    __tablename__ = "inventory"
    __table_args__ = (CheckConstraint("qty >= 0", name="qty_not_negative"),)

    player_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("players.id", ondelete="CASCADE"), primary_key=True
    )
    potion_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("potions.id", ondelete="CASCADE"), primary_key=True
    )
    qty: Mapped[int] = mapped_column(Integer, default=0, server_default="0")


class DayRecord(Base):
    """One ended day (Stats grid + day sheet). `date` is the player's local day. Switching the day-end time (say
    04:00 to 21:00) can end two days on the same local date, so the date is not unique."""

    __tablename__ = "day_records"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    player_id: Mapped[uuid.UUID] = _player_fk()
    date: Mapped[date] = mapped_column(Date, index=True)

    quests: Mapped[list["DayRecordQuest"]] = relationship(cascade="all, delete-orphan", passive_deletes=True)


class DayRecordQuest(Base):
    __tablename__ = "day_record_quests"
    __table_args__ = (CheckConstraint(f"rank IN {DAILY_RANKS}", name="day_quest_rank"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    day_record_id: Mapped[int] = mapped_column(BigInteger, ForeignKey("day_records.id", ondelete="CASCADE"), index=True)
    domain_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("domains.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(Text)
    rank: Mapped[str] = mapped_column(String(1))
    done: Mapped[bool] = mapped_column(Boolean)
    xp: Mapped[int] = mapped_column(Integer)


class XpEntry(Base):
    """One XP change (domain sheet). Amount is signed."""

    __tablename__ = "xp_log"
    __table_args__ = (CheckConstraint("source IN ('daily','special','penalty')", name="xp_source"),)

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    player_id: Mapped[uuid.UUID] = _player_fk()
    domain_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("domains.id", ondelete="CASCADE"))
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    source: Mapped[str] = mapped_column(String(8))
    name: Mapped[str] = mapped_column(Text)
    amount: Mapped[int] = mapped_column(Integer)
    level_after: Mapped[int] = mapped_column(SmallInteger)


class RankChange(Base):
    __tablename__ = "rank_changes"
    __table_args__ = (
        CheckConstraint("kind IN ('up','down')", name="rank_change_kind"),
        CheckConstraint(f"from_rank IN {ALL_RANKS} AND to_rank IN {ALL_RANKS}", name="rank_change_ranks"),
    )

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    player_id: Mapped[uuid.UUID] = _player_fk()
    kind: Mapped[str] = mapped_column(String(4))
    from_rank: Mapped[str] = mapped_column(String(1))
    to_rank: Mapped[str] = mapped_column(String(1))
    at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class PendingReport(Base):
    """A Daily Report the player has not seen yet. Several queue up after missed days (oldest first)."""

    __tablename__ = "pending_reports"

    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    player_id: Mapped[uuid.UUID] = _player_fk()
    ended_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    report: Mapped[dict] = mapped_column(JSONB)


class PendingDomainChange(Base):
    """A weight change or deletion scheduled for the next day end (one per domain)."""

    __tablename__ = "pending_domain_changes"
    __table_args__ = (
        CheckConstraint("kind IN ('weight','delete')", name="domain_change_kind"),
        CheckConstraint("kind <> 'weight' OR weight BETWEEN 1 AND 10", name="domain_change_weight"),
        UniqueConstraint("domain_id", name="one_change_per_domain"),
    )

    id: Mapped[uuid.UUID] = _uuid_pk()
    player_id: Mapped[uuid.UUID] = _player_fk()
    domain_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("domains.id", ondelete="CASCADE"))
    kind: Mapped[str] = mapped_column(String(6))
    weight: Mapped[int | None] = mapped_column(SmallInteger)
    created_at: Mapped[datetime] = _created()


class TitleEarned(Base):
    """An earned title. Domain titles use keys like "adept:<domain_id>" and are wiped with the domain."""

    __tablename__ = "titles_earned"
    __table_args__ = (UniqueConstraint("player_id", "title_key", name="title_once"),)

    id: Mapped[uuid.UUID] = _uuid_pk()
    player_id: Mapped[uuid.UUID] = _player_fk()
    title_key: Mapped[str] = mapped_column(Text)
    domain_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("domains.id", ondelete="CASCADE")
    )
    earned_at: Mapped[datetime] = _created()


class PushSubscription(Base):
    __tablename__ = "push_subscriptions"

    id: Mapped[uuid.UUID] = _uuid_pk()
    player_id: Mapped[uuid.UUID] = _player_fk()
    endpoint: Mapped[str] = mapped_column(Text, unique=True)
    p256dh: Mapped[str] = mapped_column(Text)
    auth: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = _created()


class PushLog(Base):
    """Pushes already sent, so each kind goes out at most once per day."""

    __tablename__ = "push_log"

    player_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("players.id", ondelete="CASCADE"), primary_key=True
    )
    kind: Mapped[str] = mapped_column(String(16), primary_key=True)
    # The day it belongs to (the day's end, ISO), e.g. "2026-12-18T00:00:00+05:30"
    day_key: Mapped[str] = mapped_column(Text, primary_key=True)
    sent_at: Mapped[datetime] = _created()


ALL_TABLES = [t.name for t in Base.metadata.sorted_tables]
