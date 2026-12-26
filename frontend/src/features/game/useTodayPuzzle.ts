import { useQuery } from "@tanstack/react-query";
import { apiClient } from "../../api/client";

export class PuzzleLoadError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "PuzzleLoadError";
    this.status = status;
  }
}

export function useTodayPuzzle() {
  return useQuery({
    queryKey: ["today-puzzle"],
    queryFn: async () => {
      const result = await apiClient.GET("/api/puzzles/today/");
      if (result.error) {
        throw new PuzzleLoadError(
          result.error.detail ?? "Failed to load today's puzzle.",
          result.response.status,
        );
      }
      return result.data;
    },
  });
}
