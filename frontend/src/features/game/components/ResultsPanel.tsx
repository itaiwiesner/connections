import { ShareResult } from "../ShareResult";
import { StatsScreen } from "../../stats/StatsScreen";
import type { ApiPuzzleState } from "../types";

type ResultsPanelProps = {
  puzzle: ApiPuzzleState;
};

export function ResultsPanel({ puzzle }: ResultsPanelProps) {
  return (
    <div>
      <ShareResult puzzle={puzzle} />
      <StatsScreen puzzleId={puzzle.id} />
    </div>
  );
}
