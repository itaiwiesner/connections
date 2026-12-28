import styles from "../GameBoard.module.css";

type StatusMessageProps = {
  message: string | null;
};

export function StatusMessage({ message }: StatusMessageProps) {
  return (
    <p role="status" aria-live="polite" className={styles.message}>
      {message}
    </p>
  );
}
