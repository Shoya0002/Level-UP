import { BootGuard, OnboardingGuard } from "@/components/shell/BootGuard";
import { HexBackground } from "@/components/shell/HexBackground";
import { DayWatcher } from "@/components/shell/DayWatcher";
import { OverlayHost } from "@/components/overlays/OverlayHost";
import { ScenarioSwitcher } from "@/components/shell/ScenarioSwitcher";
import { TopBar } from "@/components/shell/TopBar";

export default function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <BootGuard>
      <HexBackground />
      <TopBar />
      <OnboardingGuard need="onboarded">
        <main className="page">{children}</main>
      </OnboardingGuard>
      <DayWatcher />
      <OverlayHost />
      <ScenarioSwitcher />
    </BootGuard>
  );
}
