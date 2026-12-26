import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";

export function useTodayPuzzle() {
  return useQuery({
    queryKey: ["today-puzzle"],
    queryFn: async () => {
      const result = await apiClient.GET("/api/puzzles/today/");
      if (result.error) {
        throw new Error("Failed to load the today's puzzle");
      }
      return result.data;
    },
  });
}
