Git workflow
============

Work on a branch, not on main: git checkout -b feature/name-task. Before starting, run git checkout main and git pull.

Commit small and often, with a short prefix, for example "feat: add RFM features" or "fix: handle missing customer id".

Push the branch and open a pull request. It gets reviewed before it is merged.

Do not commit raw data, .db files or mlruns (they are in .gitignore).

For notebooks, clear heavy outputs before committing, and keep one notebook per person to avoid merge conflicts.
