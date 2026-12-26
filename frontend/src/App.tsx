import { HealthStatus } from "./features/health/HealthStatus";
import { useHealth } from "./features/health/useHealth";

export function App() {
  const healthState = useHealth();

  return (
    <main style={{ fontFamily: "sans-serif", margin: "2rem" }}>
      <h1>Connections</h1>
      <p>Scaffold check: API health</p>
      <HealthStatus state={healthState} />
    </main>
  );
}
