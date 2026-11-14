# Workflow

How a piece of work moves from Jira to `main`. Based on the course Handbook (rev2), sections on
the Kanban board, version control and working stories.

## Jira

- Site `fitappproject.atlassian.net`, project **KAN**.
- Board columns: To Do, In Progress, Review, Done.
- Every issue has a parent epic: Proposal, Frontend, Backend, Infrastructure, or Documentation
  and evaluation. Feature areas and tiers (`core`, `middle`, `stretch`) are labels.
- Story points are voted in Refinement (1, 2, 3 or 5). Anything above 5 is split.

## One issue, one branch, one pull request

1. Assign the issue to yourself and move it to **In Progress**.
2. Branch from an up-to-date `main`, named after the issue type and key:

   ```bash
   git switch main
   git pull
   git switch -c story/KAN-15
   ```

   Use `story/`, `task/` or `bug/` to match the Jira issue type.
3. Commit in small steps. Start each commit message with the key, for example
   `KAN-15 Add health endpoint`, so Jira links the commit to the issue.
4. Push and open a pull request on GitHub. Put the key in the PR title. Move the issue to
   **Review**.
5. A teammate (never the author) reviews the PR and approves it or requests changes with reasons.
   CI must be green. The reviewer merges.
6. After the merge, move the issue to **Done**. Never delete the merged branch: the course grades
   merged branches.

Never commit feature work straight to `main`: grading checks that every change sits on a branch
tied to a Jira issue.

## Git identity

Commit with your university account, set in this repository only:

```bash
git config --local user.name "<your name>"
git config --local user.email "<your student email>"
```
