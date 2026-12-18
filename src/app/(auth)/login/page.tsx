"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { AuthForm } from "@/components/auth/AuthForm";
import { USE_API } from "@/lib/data";
import { useGame } from "@/store/game";

export default function Login() {
  const router = useRouter();
  const auth = useGame((s) => s.auth);
  const loaded = useGame((s) => s.loaded);
  const onboarded = useGame((s) => s.game.onboarded);

  // The mock has no accounts. A player who is already signed in does not need this screen.
  useEffect(() => {
    if (!USE_API) router.replace("/home");
    else if (auth === "signedIn" && loaded) router.replace(onboarded ? "/home" : "/welcome");
  }, [auth, loaded, onboarded, router]);

  return USE_API && auth !== "signedIn" ? <AuthForm /> : null;
}
