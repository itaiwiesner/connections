import { usePuzzleStats } from "./usePuzzleStats";
import { useMyStats } from "./useMyStats";

const GUESS_COUNTS = [4, 5, 6, 7];

type StatsScreenProps = {
  puzzleId: number;
};

export function StatsScreen({ puzzleId }: StatsScreenProps) {
  const puzzleStatsQuery = usePuzzleStats(puzzleId);
  const myStatsQuery = useMyStats();

  if (puzzleStatsQuery.isLoading || myStatsQuery.isLoading) {
    return <p>Loading statistics...</p>;
  }
  if (puzzleStatsQuery.error || myStatsQuery.error) {
    return <p role="alert">Failed to load the statistics.</p>;
  }

  const puzzleStats = puzzleStatsQuery.data;
  const myStats = myStatsQuery.data;
  if (puzzleStats === undefined || myStats === undefined) {
    return null;
  }

  return (
    <section>
      <h2>Puzzle statistics</h2>
      <p>Players: {puzzleStats.players}</p>
      <p>Win rate: {puzzleStats.win_rate}</p>
      <ul>
        {GUESS_COUNTS.map((count) => (
          <li key={count}>
            {count} guesses:{" "}
            {puzzleStats.wins_per_guess_count[String(count)] ?? 0} solved
          </li>
        ))}
      </ul>
      <h2>All time</h2>
      <p>Played: {myStats.played}</p>
      <p>Won: {myStats.won}</p>
      <p>Win rate: {myStats.win_rate}</p>
      <p>Current streak: {myStats.current_streak}</p>
      <p>Best streak: {myStats.best_streak}</p>
      <ul>
        {GUESS_COUNTS.map((count) => (
          <li key={count}>
            {count} guesses: {myStats.wins_per_guess_count[String(count)] ?? 0}{" "}
            wins
          </li>
        ))}
      </ul>
    </section>
  );
}
