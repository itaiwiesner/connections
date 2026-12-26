import { useEffect, useState } from "react";
import { apiClient } from "../../api/client";
import type { HealthLoadState, HealthResponse } from "./types";

function isHealthResponse(value: unknown): value is HealthResponse {
  if (typeof value !== "object" || value === null) {
    return false;
  }

  const status = Reflect.get(value, "status");
  const database = Reflect.get(value, "database");
  return (
    (status === "ok" || status === "error") &&
    (database === "ok" || database === "error")
  );
}

export function useHealth(): HealthLoadState {
  const [state, setState] = useState<HealthLoadState>({ status: "loading" });

  useEffect(() => {
    let active = true;
    const controller = new AbortController();

    async function loadHealth() {
      const result = await apiClient.GET("/api/health/", {
        signal: controller.signal,
      });

      if (!active) {
        return;
      }

      if (result.data) {
        setState({ status: "ready", health: result.data });
        return;
      }

      if (isHealthResponse(result.error)) {
        setState({ status: "ready", health: result.error });
        return;
      }

      setState({ status: "error", message: "Health check failed" });
    }

    void loadHealth().catch((cause: unknown) => {
      if (!active || controller.signal.aborted) {
        return;
      }
      const message = cause instanceof Error ? cause.message : "Unknown error";
      setState({ status: "error", message });
    });

    return () => {
      active = false;
      controller.abort();
    };
  }, []);

  return state;
}
