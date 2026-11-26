# fde-wca

Work for the EPAM AI Forward Deployed Engineer program, one folder per module
(`module-0/`, `module-1/`, …). The remote is GitLab: `git@git.epam.com:rustem_agziamov/fde-wca.git`.

`input/` holds course materials downloaded from the program share. It is git-ignored
and must never be committed.

## Git workflow

### Branches and merge requests

- Never commit directly to `main`. Every change goes on a branch and lands through a
  GitLab merge request (MR).
- Name branches `<type>/<short-kebab-description>`, for example `feat/module-1-spec`
  or `docs/claude-md`.
- Open MRs with `glab`, which is authenticated for git.epam.com:

  ```sh
  git push -u origin <branch>
  glab mr create --source-branch <branch> --target-branch main \
    --title "<conventional commit title>" --description "<summary>" --remove-source-branch
  ```

- The MR title follows the conventional commit format. The description says what
  changed and why.
- Do not merge an MR unless the user asks. The user reviews and merges.

### Conventional commits

Commit messages follow [Conventional Commits 1.0](https://www.conventionalcommits.org/en/v1.0.0/):

```
<type>(<optional scope>): <imperative summary, lower case, no trailing period>

<optional body: what and why, wrapped at ~72 chars>
```

Types used in this repo:

| Type       | Use for                                                      |
| ---------- | ------------------------------------------------------------ |
| `feat`     | New deliverable, utility or capability                       |
| `fix`      | Correcting a defect in code or a deliverable                 |
| `docs`     | Specs, notes, memos, reflections, README, CLAUDE.md          |
| `test`     | Adding or changing tests or acceptance-check samples         |
| `refactor` | Code change that does not alter behaviour                    |
| `chore`    | Repo housekeeping: `.gitignore`, tooling, config             |

Use the module as the scope, for example `feat(module-0): add orders2json utility` or
`docs(module-1): draft integration spec`. Leave the scope out for repo-wide changes.
Mark breaking changes with `!` after the type or scope and a `BREAKING CHANGE:` footer.
