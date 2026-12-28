import { motion } from "framer-motion";
import styles from "../GameBoard.module.css";
import type { Feedback } from "../types";

type WordCardProps = {
  cardId: number;
  text: string;
  selected: boolean;
  selectedIndex: number;
  disabled: boolean;
  feedback: Feedback;
  onToggle: (cardId: number) => void;
};

export function WordCard({
  cardId,
  text,
  selected,
  selectedIndex,
  disabled,
  feedback,
  onToggle,
}: WordCardProps) {
  const shouldShake = feedback === "shake" && selected;
  const shouldBounce = feedback === "submitting" && selected;

  return (
    <motion.button
      layout
      type="button"
      className={styles.card}
      aria-pressed={selected}
      disabled={disabled}
      onClick={() => onToggle(cardId)}
      whileHover={!disabled && !selected ? { scale: 1.01 } : undefined}
      whileTap={!disabled ? { scale: 0.98 } : undefined}
      animate={
        shouldBounce
          ? {
              y: [0, -12, 0],
              transition: { duration: 0.35, delay: selectedIndex * 0.04 },
            }
          : shouldShake
            ? {
                x: [0, -8, 8, -6, 6, -3, 3, 0],
                transition: { duration: 0.4 },
              }
            : { x: 0, y: 0 }
      }
    >
      <span
        className={styles.cardText}
        style={{ fontSize: text.length > 10 ? "0.8rem" : "0.95rem" }}
      >
        {text}
      </span>
    </motion.button>
  );
}
