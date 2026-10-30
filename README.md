# Gym Assistant App

A responsive web app that takes every decision out of gym training except one: going to the gym.
The user sets a schedule once; each workout is prepared in advance from the user's own log by
deterministic rules, and in the gym the user taps once per set.

Senior project for SE4910. The team, advisor and full scope are in the project proposal.

## Status

Early development. The app runs locally; see [docs/hosting.md](docs/hosting.md) for the hosting
plan.

## Structure

| Path | Purpose |
|---|---|
| `backend/` | REST API and the planner (Python, FastAPI) |
| `frontend/` | Web client served by the backend (HTML, CSS, JavaScript) |
| `docs/` | Course deliverables and design notes |
| `ARCHITECTURE.md` | How the system is put together |
| `DECISIONS.md` | Significant decisions and why |
| `ROADMAP.md` | Milestones |

## Getting started

Setup instructions arrive with the first code.

## How we work

Every change is tracked in Jira (project KAN) and lands through a pull request from a branch
named after its issue. See [docs/workflow.md](docs/workflow.md).
