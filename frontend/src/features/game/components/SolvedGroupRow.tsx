import { motion } from "framer-motion";
import styles from "../GameBoard.module.css";
import { GROUP_COLORS } from "../constants";
import type { ApiGroup, ApiPuzzleState } from "../types";

type SolvedGroupRowProps = {
  group: ApiGroup;
  cardsById: Map<number, ApiPuzzleState["cards"][number]>;
};

export function SolvedGroupRow({ group, cardsById }: SolvedGroupRowProps) {
  return (
    <motion.div
      className={styles.bar}
      style={{ backgroundColor: GROUP_COLORS[group.color_level - 1] }}
      initial={{ opacity: 0, scale: 0.96, y: -10 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      transition={{ duration: 0.35, ease: "easeOut" }}
    >
      <p className={styles.barTitle}>{group.title}</p>
      <p className={styles.barWords}>
        {group.card_ids
          .map((cardId) => cardsById.get(cardId)?.text ?? "")
          .join(", ")}
      </p>
    </motion.div>
  );
}
