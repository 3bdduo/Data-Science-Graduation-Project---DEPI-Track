# Git Workflow
1. Never commit directly to `main`. Create a branch: `git checkout -b feature/<name>-<task>`
2. Commit small and often: `feat: add RFM features`, `fix: handle missing customer id`
3. Push and open a Pull Request; the Team Lead reviews and merges.
4. Before starting work: `git checkout main && git pull`
5. Do not commit raw data, `.db`, `mlruns/` (already in `.gitignore`).
6. Notebooks: clear heavy outputs before commit; one notebook per owner to avoid merge conflicts.
