import type { HealthLoadState } from "./types";

type HealthStatusProps = {
  state: HealthLoadState;
};

export function HealthStatus({ state }: HealthStatusProps) {
  if (state.status === "loading") {
    return <p>Loading...</p>;
  }

  if (state.status === "error") {
    return <p role="alert">Error: {state.message}</p>;
  }

  return (
    <dl>
      <dt>Status</dt>
      <dd>{state.health.status}</dd>
      <dt>Database</dt>
      <dd>{state.health.database}</dd>
    </dl>
  );
}
