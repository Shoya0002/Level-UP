import { BootGuard } from "@/components/shell/BootGuard";
import { HexBackground } from "@/components/shell/HexBackground";
import { OnboardMute } from "@/components/onboarding/bits";

/** Sign in / create account. Like Welcome: no top bar. */
export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <BootGuard>
      <HexBackground />
      <div className="ob-scrim" aria-hidden="true" />
      <OnboardMute />
      {children}
    </BootGuard>
  );
}
