import { useReducer } from "react";
import { GROUP_SIZE } from "./constants";

export type GameBoardState = {
  /** Card ids currently selected; at most GROUP_SIZE (4). */
  selected: number[];
  /** Display order of card ids; null means the puzzle's card order. */
  order: number[] | null;
};

export type GameBoardAction =
  { type: "toggle"; cardId: number } | { type: "clear" } | { type: "shuffle" };

function toggleCard(state: GameBoardState, cardId: number): GameBoardState {
  if (state.selected.includes(cardId)) {
    return { ...state, selected: state.selected.filter((id) => id !== cardId) };
  }
  if (state.selected.length >= GROUP_SIZE) {
    return state;
  }
  return { ...state, selected: [...state.selected, cardId] };
}

function shuffleOrder(ids: number[]): number[] {
  const order = [...ids];
  for (let i = order.length - 1; i > 0; i -= 1) {
    const j = Math.floor(Math.random() * (i + 1));
    [order[i], order[j]] = [order[j], order[i]];
  }
  return order;
}

export function useGameBoard(allCardIds: number[]) {
  function reducer(
    state: GameBoardState,
    action: GameBoardAction,
  ): GameBoardState {
    switch (action.type) {
      case "toggle":
        return toggleCard(state, action.cardId);
      case "clear":
        return { ...state, selected: [] };
      case "shuffle":
        return { ...state, order: shuffleOrder(allCardIds) };
    }
  }

  const [state, dispatch] = useReducer(reducer, {
    selected: [],
    order: null,
  } satisfies GameBoardState);

  return {
    selected: state.selected,
    order: state.order ?? allCardIds,
    actions: {
      toggleCard: (cardId: number) => dispatch({ type: "toggle", cardId }),
      clearSelection: () => dispatch({ type: "clear" }),
      shuffle: () => dispatch({ type: "shuffle" }),
    },
  };
}
