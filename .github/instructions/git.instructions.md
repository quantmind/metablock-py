---
applyTo: '**'
---

# Git Instructions

Every change reaches `main` through a pull request. **Agents never commit to `main` and
never push to it**, and GitHub refuses a direct push.

1. Before the first change, check the branch with `git branch --show-current`. On
   `main`, update it with `git pull --ff-only` and create a branch from it:
   `git switch -c cl.<short-name>`. Changes already made on `main` move to the new
   branch with the same command.
2. Work and commit on that branch.
3. Push it with `git push -u origin HEAD` and open a pull request to `main` with
   `gh pr create`.
4. The developer merges the pull request once the checks pass. An agent does not merge it.

An agent creates the branch without asking, but commits, pushes and opens the pull
request only when the developer asks. When the work is done and the developer has not
asked yet, offer to do it.

In the `schema` workflow the agent does none of this: the workflow creates the branch and
the pull request, see [update.instructions.md](./update.instructions.md).

The release tags are the only thing pushed from `main`, by the developer, see
[release.instructions.md](./release.instructions.md).
