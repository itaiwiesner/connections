import { useEffect, useState } from "react";
import { apiClient } from "../../api/client";
import type { HealthLoadState } from "./types";

export function useHealth(): HealthLoadState {
  const [state, setState] = useState<HealthLoadState>({ status: "loading" });

  useEffect(() => {
    let active = true;

    async function loadHealth() {
      const result = await apiClient.GET("/api/health/");

      if (!active) {
        return;
      }

      if (result.data) {
        setState({ status: "ready", health: result.data });
        return;
      }

      if (result.error) {
        setState({ status: "ready", health: result.error });
        return;
      }

      setState({ status: "error", message: "Health check failed" });
    }

    void loadHealth().catch((cause: unknown) => {
      if (!active) {
        return;
      }
      const message = cause instanceof Error ? cause.message : "Unknown error";
      setState({ status: "error", message });
    });

    return () => {
      active = false;
    };
  }, []);

  return state;
}
