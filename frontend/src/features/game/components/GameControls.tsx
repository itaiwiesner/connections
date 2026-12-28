import styles from "../GameBoard.module.css";
import { GROUP_SIZE } from "../constants";

type GameControlsProps = {
  isPlaying: boolean;
  selectedCount: number;
  isSubmitting: boolean;
  onShuffle: () => void;
  onClearSelection: () => void;
  onSubmit: () => void;
};

export function GameControls({
  isPlaying,
  selectedCount,
  isSubmitting,
  onShuffle,
  onClearSelection,
  onSubmit,
}: GameControlsProps) {
  return (
    <div className={styles.controls}>
      <button
        type="button"
        className={styles.controlButton}
        onClick={onShuffle}
        disabled={!isPlaying || isSubmitting}
      >
        Shuffle
      </button>
      <button
        type="button"
        className={styles.controlButton}
        onClick={onClearSelection}
        disabled={!isPlaying || selectedCount === 0 || isSubmitting}
      >
        Deselect all
      </button>
      <button
        type="button"
        className={`${styles.controlButton} ${styles.submitButton}`}
        onClick={onSubmit}
        disabled={!isPlaying || selectedCount !== GROUP_SIZE || isSubmitting}
      >
        Submit
      </button>
    </div>
  );
}
