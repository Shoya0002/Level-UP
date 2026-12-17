import { BootGuard, OnboardingGuard } from "@/components/shell/BootGuard";
import { HexBackground } from "@/components/shell/HexBackground";
import { ScenarioSwitcher } from "@/components/shell/ScenarioSwitcher";
import { OnboardMute } from "@/components/onboarding/bits";

/** Welcome and onboarding: no top bar (the logo mark is not used here, by design). */
export default function OnboardingLayout({ children }: { children: React.ReactNode }) {
  return (
    <BootGuard>
      <HexBackground />
      <div className="ob-scrim" aria-hidden="true" />
      <OnboardMute />
      <OnboardingGuard need="not-onboarded">{children}</OnboardingGuard>
      <ScenarioSwitcher />
    </BootGuard>
  );
}
