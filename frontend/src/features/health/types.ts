import type { components } from "../../api/schema";

export type HealthResponse = components["schemas"]["HealthResponse"];

export type HealthLoadState =
  | { status: "loading" }
  | { status: "ready"; health: HealthResponse }
  | { status: "error"; message: string };
