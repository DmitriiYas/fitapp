# UniProject

University group project. Course requirements (e.g. tracking work in JIRA) are mandatory even
where they feel like overhead.

## Hard rules

- **Confidentiality:** nothing from the user's other projects on this machine (code, notes,
  memory, docs, configs) may be copied, quoted or referenced here. Write everything fresh.
- **Git identity:** this repo uses the university account only, set in the repo's local
  `.git/config`. Never commit with the personal global identity and never add personal
  repositories as remotes. A pre-commit hook refuses commits until a local identity is set.

## Layout

- `backend/` server-side code
- `frontend/` client app
- `docs/` course deliverables and design notes
- `ARCHITECTURE.md`, `DECISIONS.md`, `ROADMAP.md` living project docs
