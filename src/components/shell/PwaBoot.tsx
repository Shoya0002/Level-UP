"use client";

import { useEffect } from "react";
import { USE_API } from "@/lib/data";
import { captureInstallOffer } from "@/lib/install";
import { registerWorker } from "@/lib/push";

/** With the server: registers the service worker (push) and keeps the browser's install offer for Profile. */
export function PwaBoot() {
  useEffect(() => {
    if (!USE_API) return;
    captureInstallOffer();
    void registerWorker();
  }, []);
  return null;
}
