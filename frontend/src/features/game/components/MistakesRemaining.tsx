import styles from "../GameBoard.module.css";
import { MAX_MISTAKES } from "../constants";

type MistakesRemainingProps = {
  mistakes: number;
};

export function MistakesRemaining({ mistakes }: MistakesRemainingProps) {
  const remaining = MAX_MISTAKES - mistakes;
  return (
    <p
      className={styles.mistakes}
      aria-label={`Mistakes remaining: ${remaining}`}
    >
      <span className={styles.mistakesLabel}>Mistakes remaining:</span>
      <span className={styles.dots}>
        {Array.from({ length: MAX_MISTAKES }, (_, index) => (
          <span
            key={index}
            aria-hidden="true"
            className={
              index < remaining ? styles.dot : `${styles.dot} ${styles.dotUsed}`
            }
          />
        ))}
      </span>
    </p>
  );
}
