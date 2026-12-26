import { useCallback } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { apiClient } from "../../api/client";
import type { ApiPuzzleState } from "./types";

export function useGuessSubmit() {
  const queryClient = useQueryClient();

  return useCallback(
    async (puzzle: ApiPuzzleState, cardIds: number[]) => {
      const result = await apiClient.POST("/api/puzzles/{puzzle_id}/guesses/", {
        params: { path: { puzzle_id: puzzle.id } },
        body: { card_ids: cardIds },
      });
      if (result.error) {
        throw new Error(result.error.detail ?? "Guess failed");
      }
      await queryClient.invalidateQueries({ queryKey: ["today-puzzle"] });
      return result.data;
    },
    [queryClient],
  );
}
