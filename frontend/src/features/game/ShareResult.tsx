import { useState } from "react";
import { buildEmojiGrid } from "./share";
import type { ApiPuzzleState } from "./types";

type ShareResultProps = {
  puzzle: ApiPuzzleState;
};

export function ShareResult({ puzzle }: ShareResultProps) {
  const [copied, setCopied] = useState(false);
  const grid = buildEmojiGrid(puzzle);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(grid);
      setCopied(true);
    } catch {
      setCopied(false);
    }
  };

  return (
    <section>
      <h2>Share</h2>
      <pre aria-label="Result grid">{grid}</pre>
      <button type="button" onClick={handleCopy}>
        {copied ? "Copied" : "Copy result"}
      </button>
    </section>
  );
}
