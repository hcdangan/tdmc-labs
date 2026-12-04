"use client";

import { useEffect, useState } from "react";

import { redactPayload } from "@/lib/api";

/**
 * Redacts a display payload through the Python service (Presidio + asterisks).
 * Falls back to the original payload if the redaction service is unavailable.
 */
export function useRedacted<T>(value: T): T {
  const [redacted, setRedacted] = useState<T>(value);

  useEffect(() => {
    let active = true;
    redactPayload(value)
      .then((result) => {
        if (active) setRedacted(result);
      })
      .catch(() => {
        if (active) setRedacted(value);
      });
    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return redacted;
}
