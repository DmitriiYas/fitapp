# UniProject

University group project. Course requirements (e.g. tracking work in JIRA) are mandatory even
where they feel like overhead.

## Hard rules

- **Confidentiality:** nothing from the user's other projects on this machine (code, notes,
  memory, docs, configs) may be copied, quoted or referenced here. Write everything fresh.
- **Git identity:** this repo uses the university account only, set in the repo's local
  `.git/config`. Never commit with the personal global identity and never add personal
  repositories as remotes. A pre-commit hook refuses commits until a local identity is set.

## Course git rules (Handbook rev2, pp. 38, 42-44, 49)

- The repo lives on GitHub. Merges go through GitHub pull requests, which double as code review.
- Each branch is named after the Jira issue it implements: `story/<KEY>`, `task/<KEY>` or
  `bug/<KEY>`.
- Grading checks branch names, commit history and Jira links. A repo without commits on a
  branch tied to a Jira issue gets 0 points, so never commit feature work straight to `main`.

## Layout

- `backend/` server-side code
- `frontend/` client app
- `docs/` course deliverables and design notes
- `ARCHITECTURE.md`, `DECISIONS.md`, `ROADMAP.md` living project docs
