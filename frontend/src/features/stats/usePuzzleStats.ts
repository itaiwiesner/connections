import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import type { ApiPuzzleStats } from "./types";

export function usePuzzleStats(puzzleId: number) {
  return useQuery({
    queryKey: ["puzzle-stats", puzzleId],
    queryFn: async (): Promise<ApiPuzzleStats> => {
      const result = await apiClient.GET("/api/puzzles/{puzzle_id}/stats/", {
        params: { path: { puzzle_id: puzzleId } },
      });
      if (result.error) {
        throw new Error(
          result.error.detail ?? "Failed to load the puzzle statistics",
        );
      }
      return result.data;
    },
  });
}
