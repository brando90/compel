# Agent instructions

**TLDR:** Brando Miranda (`brando90`) is the sole owner of both Compel GitHub repositories. Keep them in sync on every push and every merge.

This is the paper repo for Compel (LaTeX, DMLR submission package, OpenReview records). Experiments live in the `marin/` submodule. These instructions apply to every coding agent (Cursor, Claude Code, Codex, and others).

## Repositories

| Role | URL |
|---|---|
| Personal mirror / working repo | https://github.com/brando90/compel |
| Lab org repo | https://github.com/stair-lab/compel |

`origin` on a working checkout is usually `brando90/compel`. The lab copy is `stair-lab/compel`. Both remotes must carry the same commits.

## Sync on every push and merge

When you push or merge, update **both** repositories if this environment can write to both.

1. Push the branch, and any merge to the default branch, to https://github.com/brando90/compel.
2. Push the same commits to https://github.com/stair-lab/compel.
3. Do this on every push and every merge, not only at the end of a task.

If a remote is missing, add it without removing the other:

```bash
git remote add origin https://github.com/brando90/compel.git        # if missing
git remote add stair-lab https://github.com/stair-lab/compel.git    # if missing
git push origin HEAD
git push stair-lab HEAD
```

Use the same branch name and the same commit SHAs on both. When you can write to both, do not leave one repository ahead of the other.

## When org write permission is missing

Cloud agents, CI, and other automated environments often can push to `brando90/compel` and cannot push to the `stair-lab` org. If a push to `stair-lab/compel` fails because of permissions:

- Finish the push to `brando90/compel`.
- Tell Brando Miranda explicitly that `stair-lab/compel` was not updated.
- Remind him to mirror those same commits to https://github.com/stair-lab/compel (same branch, same SHAs).

Do not force-push or rewrite history to paper over a missing mirror.
