import createClient from "openapi-fetch";
import type { paths } from "./schema";

const baseUrl =
  typeof window === "undefined" ? "http://localhost" : window.location.origin;

export const apiClient = createClient<paths>({ baseUrl });
