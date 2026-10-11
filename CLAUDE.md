# UniProject

University group project. Course requirements (Jira, GitHub, branch naming) are mandatory even
where they feel like overhead. Keep this file short: rules here are ones an agent must actually
follow, so every line should earn its place.

## Hard rules

- **Confidentiality:** nothing from the user's other projects on this machine (code, notes,
  memory, docs, configs, names) may be copied, quoted or referenced here. Write everything fresh.
- **Git identity:** this repo commits only as the university account, set in the repo's local
  `.git/config`, and pushes only through the `github-uni` SSH alias. Never use the personal global
  identity, never add other repositories as remotes. A pre-commit hook refuses commits until a
  local identity is set.

## Course git rules (Handbook rev2, pp. 38, 42-44, 49)

- The repo lives on GitHub. Merges go through GitHub pull requests, which double as code review.
- Each branch is named after the Jira issue it implements: `story/<KEY>`, `task/<KEY>` or
  `bug/<KEY>`.
- Grading checks branch names, commit history and Jira links. A repo without commits on a
  branch tied to a Jira issue gets 0 points, so never commit feature work straight to `main`.
- One branch and one PR per Jira issue. Mention the issue key in commit messages.
- Before pushing a follow-up to a PR branch, check the PR is still open. A push to a merged
  branch succeeds silently and goes nowhere.

## How to work

1. **Do what was asked.** If the task says X, do X, not a Y that seems better. If the task looks
   wrong, stop and ask instead of quietly changing it.
2. **No "while I'm here" changes.** A bug fix fixes that bug. Note other problems you spot
   (a Jira issue or a line in `ROADMAP.md`) rather than fixing them in the same change.
3. **Reuse before you write.** Check whether a helper for the job already exists before adding a
   new one. No new layers, frameworks or patterns unless the task needs them.
4. **Respect recorded decisions.** `DECISIONS.md` holds settled calls. If one looks wrong, ask
   before overriding it, and record any new decision there with date and reason.
5. **Check the engineering rules.** Before any code change, check it against
   `docs/engineering-rules.md` §1 (clean code), every time. Principles and patterns (§2–§3) only
   when the change is bigger than one function. For non-trivial work follow the five-step cycle
   in §4: analysis, rules, draft, rules again, better draft.
6. **Verify before calling it done.** At minimum a syntax check for every changed file, plus
   the tests or a quick manual run of what changed. Say plainly what was and wasn't checked.
7. **Review bigger changes.** For a new file, a multi-file change or a schema change, run a
   review pass (a review subagent or a careful self-review of the diff) before committing.
   A review finding needs a concrete failure scenario; style taste alone is not a finding.

## Code

- **No hardcoding.** Secrets, URLs, hosts, ports and tunable limits come from config or `.env`.
  `.env` is never committed; `.env.example` holds placeholders.
- **Database changes go through migrations**, never by editing the schema by hand.
- **Text in code, tests, refactoring:** see `docs/engineering-rules.md` §4–§5.

## Layout

- `backend/` server-side code
- `frontend/` client app
- `docs/` course deliverables and design notes; `docs/engineering-rules.md` clean code,
  OOP, patterns and working practices
- `ARCHITECTURE.md` where things live, `DECISIONS.md` settled calls, `ROADMAP.md` plan
