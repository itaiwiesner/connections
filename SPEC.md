# Spec: Connections clone

## Core (must have)
### Board
- 4x4 grid of shuffled words
- Select up to 4; tap again to deselect
- Buttons: Shuffle, Deselect all, Submit (enabled only with 4 selected)

### Play
- 4 mistakes, shown as dots
- A correct group collapses into a colored bar with its title
- Group colors by level: yellow, green, blue, purple
- "One away" and "Already guessed" messages
- On a loss, reveal the remaining groups
- Refreshing the page restores the game

### End-of-game statistics
Shown when the game ends, and reopenable afterwards.

**Today's puzzle (all players)**
- Bar chart: how many players solved it in 4, 5, 6 and 7 guesses, and how many failed
- Number of players and win rate
- The current player's bar is highlighted

**All time (current player)**
- Played, won, win rate
- Current and best streak
- Distribution of guesses across solved puzzles

### Admin screen (Django admin, customized)
- List of puzzles by date, filtered by upcoming/past/draft and by difficulty
- Create, edit, reschedule and delete tomorrow's and future puzzles
- Warning for upcoming days with no puzzle
- Preview a puzzle before publishing
- Upload a JSON file of puzzles into the database

### Difficulty
- Each puzzle is easy, medium or hard, chosen by the author
- Shown to players on the board
- The admin also shows the actual win rate, to check the author's rating

### Upload format

    [
      {
        "date": "2027-01-05",
        "difficulty": "medium",
        "groups": [
          {"level": 1, "title": "Fruits", "words": ["APPLE", "MANGO", "PEAR", "FIG"]},
          {"level": 2, "title": "Planets", "words": ["MARS", "VENUS", "SATURN", "NEPTUNE"]},
          {"level": 3, "title": "Chess pieces", "words": ["KING", "ROOK", "BISHOP", "KNIGHT"]},
          {"level": 4, "title": "___ fish", "words": ["SWORD", "STAR", "JELLY", "CAT"]}
        ]
      }
    ]

`date` is optional; without it the puzzle is saved as a draft. Uploaded puzzles with a
date are published.

### Quality
- A seed command loads at least 7 original puzzles, including today's
- Works on a 360px wide phone and on desktop
- Keyboard playable
- Loading and error states, including a day with no puzzle
- README with setup steps

## Polish (after core works)
- Interactions match the familiar Connections feel (no NYT branding/assets): mouse click toggles selection, selected cards are clearly highlighted, deselect/shuffle/submit buttons behave like the original game.
- Animations: selected cards bounce up on submit; a wrong or one-away guess shakes the selected row; a correct group collapses/moves to the top as a solved color bar; card reordering/shuffle feels smooth.
- Long words shrink to fit their card

## Bonuses, in order of value for effort
| Bonus | Effort | What it shows |
|---|---|---|
| Share result as an emoji grid | Small | Product sense |
| Archive of past puzzles, filtered by difficulty | Small | Routing, listing API |
| CI, and the whole app in Docker Compose | Medium | Delivery practice |
| Google or GitLab sign-in, stats across devices | Medium | Extending via `PlayerResolver` |
| Create your own puzzle and share a link | Medium | Validation, rate limiting |
| Hebrew puzzles with right-to-left layout | Medium | Internationalization |
| AI-suggested puzzle drafts, reviewed in admin | Medium | LLM integration |
| Live co-op room | Large | Django Channels, WebSockets |

## Milestones
1. Scaffold both apps, PostgreSQL in Docker Compose, proxy, lint and test tooling
2. Models, seed data
3. Game domain, service and API, with tests
4. Playable board
5. Statistics API and end-of-game screen
6. Admin scheduling and upload
7. Persistence, errors, mobile, accessibility
8. Polish, bonuses, README, end-to-end test
