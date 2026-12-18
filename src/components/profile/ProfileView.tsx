"use client";

import { useState } from "react";
import { validateIdentity } from "@/lib/game/profile";
import { useGame } from "@/store/game";
import { DomainsCard } from "./DomainsCard";
import { TitlesCard } from "./TitlesCard";
import { DetailsCard, identityOf, PlayerCard, type Identity } from "./IdentityCards";
import { AboutCard, DangerCard, DataCard, PrefsCard } from "./SettingsCards";

/** Profile tab. The identity fields are edited in a local draft and saved with "Save changes"; domains, switches and day end apply at once. */
function ProfileInner() {
  const game = useGame((s) => s.game);
  const save = useGame((s) => s.saveProfile);
  const [id, setId] = useState<Identity>(() => identityOf(game));
  const [saved, setSaved] = useState(false);
  const { errors, valid } = validateIdentity(id);
  const stored = identityOf(game);
  const dirty = (Object.keys(id) as (keyof Identity)[]).some((k) => id[k] !== stored[k]);
  const change = (p: Partial<Identity>) => { setId((x) => ({ ...x, ...p })); setSaved(false); };
  const [saveError, setSaveError] = useState("");
  const onSave = async () => {
    const err = await save(id, { avatarId: id.avatarId, avatarUrl: id.avatarId === "up" ? id.avatarUrl : undefined });
    setSaveError(err ?? "");
    if (!err) setSaved(true);
  };
  return (
    <div className="pf">
      <div className="pf-row2">
        <PlayerCard game={game} id={id} errors={errors} onChange={change} />
        <DetailsCard id={id} errors={errors} canSave={dirty && valid} saved={saved && !dirty} error={saveError} onChange={change} onSave={() => void onSave()} />
      </div>
      <DomainsCard />
      <TitlesCard game={game} />
      <div className="pf-row3">
        <PrefsCard game={game} />
        <DataCard game={game} />
      </div>
      <div className="pf-row4">
        <DangerCard game={game} />
        <AboutCard />
      </div>
    </div>
  );
}

export function ProfileView() {
  const scenario = useGame((s) => s.scenario);
  return <ProfileInner key={scenario} />;
}
