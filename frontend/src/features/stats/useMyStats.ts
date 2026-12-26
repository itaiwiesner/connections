import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import type { ApiPlayerStats } from "./types";

export function useMyStats() {
  return useQuery({
    queryKey: ["my-stats"],
    queryFn: async (): Promise<ApiPlayerStats> => {
      const result = await apiClient.GET("/api/me/stats/");
      if (result.error) {
        throw new Error(
          result.error.detail ?? "Failed to load your statistics",
        );
      }
      return result.data;
    },
  });
}
