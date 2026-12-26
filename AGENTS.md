# AGENTS.md

A clone of the Connections word puzzle: 16 words, 4 hidden groups of 4, 4 mistakes allowed.
Features and scope are in `SPEC.md`. Read it before starting a feature.

## Stack
- Backend: Python 3.14, Django 5.2 LTS, Django REST Framework
- Database: PostgreSQL 18 (Docker Compose for local development), psycopg 3
- Frontend: React 19, TypeScript (strict), Vite, TanStack Query, CSS Modules, Motion
- Tooling: uv, Ruff, pytest + pytest-django, ESLint, Prettier, Vitest + React Testing Library, Playwright
- API contract: drf-spectacular (OpenAPI schema), openapi-typescript (types), openapi-fetch (client)
- Node: current LTS; package manager: pnpm only (commit `pnpm-lock.yaml`, never add `package-lock.json`)

Ask before adding any other dependency.

## Skills
All project skills live in `.agents/skills/` and are committed here as the single source
of truth. Do not install or keep duplicate skill copies in tool-specific directories
(e.g. `.claude/skills/`, `.codex/skills/`, `data/skills/`). Adding or updating a skill
means changing only `.agents/skills/`.

## Layout
    backend/
      config/            Django settings and root URLs
      players/           who is playing
        models.py        Player
        resolvers.py     PlayerResolver protocol and CookiePlayerResolver
        middleware.py    writes the player cookie
      game/
        domain.py        game rules: pure Python, no Django imports
        services.py      use cases: load, apply rules, save
        models.py
        serializers.py
        views.py         thin: validate, call a service, serialize
        importer.py      parse and validate uploaded puzzle files
        admin.py         puzzle scheduling, authoring and upload
        tests/
    frontend/
      src/
        api/             typed API client and response types
        features/game/   components and hooks
        features/stats/  end-of-game statistics
        components/      shared UI

## Commands
Keep this section true. If a command changes, update it in the same change.

Database (run in the repo root; copy `.env.example` to `.env` first):

    docker compose up -d --wait

Backend (run in `backend/`):

    export UV_ENV_FILE=../.env
    uv sync
    uv run python manage.py migrate
    uv run python manage.py runserver
    uv run pytest
    uv run ruff check . && uv run ruff format --check .

Frontend (run in `frontend/`):

    pnpm install
    pnpm dev
    pnpm test
    pnpm lint
    pnpm typecheck
    pnpm build

API types (run in the repo root after any serializer, view or URL change):

    (cd backend && uv run python manage.py spectacular --file ../openapi.yaml --validate --fail-on-warn)
    (cd frontend && pnpm gen:api)

`gen:api` is `openapi-typescript ../openapi.yaml -o src/api/schema.d.ts`.

## Architecture rules
1. **The server is the only judge.** Never send group membership, titles or difficulty
   for an unsolved group to the client. The full solution is sent only after the game ends.
2. Game rules live in `domain.py`, not in views, serializers, models or React components.
3. The server owns game state (mistakes, solved groups, past guesses). The client owns
   only UI state (current selection, card order, animations).
4. Players are anonymous in the core version, remembered by their own signed cookie,
   separate from the Django session that signs in staff.
   How a player is identified is hidden behind `PlayerResolver` (see "Player identity").
5. The Vite dev server proxies `/api` to Django, so both share one origin. Do not add CORS.
6. DRF does not enforce CSRF for anonymous requests. Protect POST views explicitly
   with `csrf_protect`, and set the cookie on the first GET with `ensure_csrf_cookie`.

## Database
- PostgreSQL everywhere, including tests and CI. No SQLite fallback.
- Settings read `POSTGRES_*` and `DJANGO_SECRET_KEY` from the environment, with no
  default for passwords or the secret key.
- Enforce uniqueness with database constraints, not only in Python.
- When handling a guess, lock the game row with `select_for_update`.

## Data model
- `Puzzle`: `date` (unique, empty for drafts), `is_published`,
  `difficulty` (easy/medium/hard, set by the author)
- `Group`: puzzle, `title`, `color_level` (1-4, unique per puzzle)
- `Card`: group, `text` (unique within a puzzle)
- `Player`: UUID id, `created_at`
- `Game`: player, puzzle, `status` (playing/won/lost), `mistakes`, `finished_at`;
  unique per (player, puzzle)
- `Guess`: game, sorted card ids, `result`, `created_at`

A published puzzle has a date, a difficulty and exactly 4 groups of 4 cards. Enforce this
when publishing. Do not store statistics; compute them from `Game` and `Guess`.

## API
| Method | Path | Returns |
|---|---|---|
| GET | `/api/puzzles/today/` | puzzle id, date, cards (id, text), game state |
| GET | `/api/puzzles/{id}/` | same, for a published past puzzle |
| POST | `/api/puzzles/{id}/guesses/` | body `{"card_ids": [4 ids]}`; result and new state |
| GET | `/api/puzzles/{id}/stats/` | all players' results; 403 until your game is finished |
| GET | `/api/me/stats/` | the current player's all-time statistics |

`result` is `correct`, `one_away` or `incorrect`.

## Game rules
- A guess is exactly 4 distinct, unsolved cards from this puzzle. Otherwise return 400.
- `one_away` means exactly 3 of the 4 belong to one group. It still costs a mistake.
- Repeating an earlier guess (in any order) returns 409 and costs nothing.
- The 4th mistake loses the game. Solving the 4th group wins it.
- A finished game accepts no more guesses.
- "Today" is decided by the server, in `TIME_ZONE = "Asia/Jerusalem"`.
- Handle each guess in a transaction, so a double submit cannot count twice.

## Statistics rules
- One game per player per puzzle. Only finished games count.
- Guess count = accepted guesses (correct, one away, incorrect). A win takes 4 to 7.
- Puzzle statistics: players, win rate, wins per guess count, and losses.
- Player statistics: played, won, win rate, current streak, best streak, wins per
  guess count.
- A streak counts consecutive puzzle dates won on their own date. A loss or a missed
  date ends it. Today does not end it while still unplayed.

## Admin rules
- Staff only, using Django's authentication (username and password, `is_staff`).
  Accounts are created with `createsuperuser`; there is no public sign-up.
- `SESSION_COOKIE_AGE` is 8 hours. Outside development the session and CSRF cookies are
  `Secure`.
- Only puzzles dated after today, and drafts, can be edited or deleted. Today's and past
  puzzles are read-only.
- Publishing or uploading cannot use a taken date or a date before tomorrow. The seed
  command is the one exception.
- An upload is all or nothing, reports every error with its puzzle and field, and goes
  through the same validation as the admin form.

## Player identity
Login mechanisms (Google, GitLab SSO, others) must be addable without changing the game.

    class PlayerResolver(Protocol):
        def resolve(self, request: HttpRequest) -> Player | None: ...

- `settings.PLAYER_RESOLVERS` lists resolver classes. They are tried in order and the
  first player returned wins. `CookiePlayerResolver` is last and always returns one,
  creating it if needed. It reads a signed `player_id` cookie; middleware sets or renews
  it (one year, `HttpOnly`, `SameSite=Lax`, `Secure` outside development).
- Views get the player from one function, `get_current_player(request)`. Services receive
  a `Player`. Nothing in `game/` reads the session, `request.user` or provider data.

Adding sign-in later (do not build it now):
1. Use `django-allauth`, which has Google and GitLab providers and stores external accounts.
2. Add a nullable one-to-one `Player.user`.
3. Add `AuthenticatedPlayerResolver` ahead of the cookie resolver.
4. On login, attach the anonymous player to the user. If the user already has a player,
   move the anonymous games to it, keeping the user's game when both played a puzzle.

A further provider should then need only configuration.

## API contract
- DRF serializers are the single source of truth for API types.
- Describe each view with `@extend_schema`: request, response and error codes. Use
  separate request and response serializers, and `ChoiceField` for statuses and results.
- Never edit `openapi.yaml` or `schema.d.ts` by hand, and never hand-write a type that the
  schema already describes. Commit both files with the change that produced them.
- Frontend requests go through the `openapi-fetch` client typed with the generated `paths`.
- CI regenerates both files and fails if they differ from what is committed.

## Software design
SOLID, as it applies here:
- Single responsibility: the layers below each have one reason to change.
- Open/closed: a new login method is a new resolver or provider, not an edit to `game/`.
- Liskov: every resolver honors the protocol; run the same contract tests against each.
- Interface segregation: protocols stay as small as their caller needs.
- Dependency inversion: the game depends on `Player` and `PlayerResolver`, never on a
  login mechanism.

Dependencies point one way:

    views -> services -> domain
                      -> models

- `domain.py` takes plain values and returns plain values. It never touches the database,
  the request or the clock. Example: `evaluate_guess(groups, card_ids) -> GuessResult`.
- `services.py` owns transactions and persistence. It knows nothing about HTTP.
- `views.py` owns HTTP: parse the request, call one service, serialize the response.
- Domain and service code raise named exceptions (`DuplicateGuess`, `GameOver`,
  `InvalidGuess`). One exception handler maps them to status codes.
- Pass in what varies, such as today's date or the shuffle seed, so tests control it.
- Frontend: `api/` does the fetching, hooks hold behavior, components render props.
  Components never call `fetch`.
- Model UI states as discriminated unions, not as several booleans that can contradict.
- Derive values during render instead of copying them into state.

## Clean code
- Names use the game's words: puzzle, group, card, guess, mistake. One word per concept
  in the backend, the API and the frontend.
- A function does one thing at one level of abstraction. Prefer early returns to nesting.
- No magic numbers: `GROUP_SIZE`, `GROUP_COUNT`, `MAX_MISTAKES`.
- Use enums or union types for statuses and results, not loose strings.
- Comments explain why. Delete commented-out code and unused code.
- Do not add an abstraction, option or layer until something needs it. No repository
  layer over the Django ORM. No interface with a single implementation, except
  `PlayerResolver`, where more implementations are a stated requirement.
- Remove duplicated knowledge (a rule stated twice). Similar-looking code may stay.
- Aim for files under about 200 lines; past that, check whether they do two jobs.

## Code style
- Python: type hints on service functions. Keep queries free of N+1.
- TypeScript: no `any`, no non-null `!`. API types come from the generated schema.
- React: function components and hooks. Server data goes through TanStack Query,
  local game UI through `useReducer`.
- Accessibility: cards are real buttons with `aria-pressed`; results are announced
  in an `aria-live` region; color is never the only signal.

## Testing
- Every game rule has a unit test in `domain.py` terms, without a database,
  including the invalid cases.
- Service and API tests use the database and cover persistence and status codes.
- Test behavior, not private helpers.
- A test asserts that the puzzle response leaks no solution data.
- Frontend tests cover selection, submit, one-away and game over.

## Working agreement
- For a change touching both sides, agree on the API shape first.
- Before finishing, reread the diff against "Software design" and "Clean code".
- Record a significant design choice and its reason in `docs/decisions.md`.
- A task is done when tests, lint, typecheck and build pass. Report any you could not run.
- Use Git for version control. Work on a named branch per milestone or feature (for example `milestone/1-scaffold` or `feat/health-endpoint`); keep `dev` stable and do not commit work-in-progress directly to `dev`.
- Make small, logical commits with imperative messages. Never commit `.env`, secrets, the database, or local runtime artifacts.
- Manage versions in Git with annotated semantic-version tags (for example `v0.1.0`) when a milestone is complete and verified. Record the version/milestone in commit messages or tags, not in ad-hoc files.
- Do not copy puzzles, branding or assets from The New York Times. Write original puzzles.
