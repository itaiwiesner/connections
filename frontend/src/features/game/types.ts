import type { components } from "../../api/schema";

export type ApiPuzzleState = components["schemas"]["PuzzleStateResponse"];
export type ApiGuess = components["schemas"]["GuessRecordResponse"];
export type ApiGroup = components["schemas"]["GroupResponse"];

export type Feedback = "idle" | "submitting" | "shake" | "correct";
