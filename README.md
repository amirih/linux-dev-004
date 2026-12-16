# GitHub Contribution Writer

Generate random Git commits or draw text and sentences in your GitHub contribution graph. Customize the date range, commits per day, excluded weekdays, and existing commit history.

**Script:** [code/main.py](code/main.py)

## Requirements

- Python 3.9 or newer
- Git
- A clean Git working directory on a branch
- A configured `origin` remote when pushing to GitHub

Run the script from within the repository you want to modify.

```bash
python code/main.py START_DATE END_DATE MIN_COMMIT MAX_COMMIT [OPTIONS]
```

Both dates are inclusive and use the `YYYY-MM-DD` format. A single commit count is treated as an exact daily count. When both counts are omitted, the default is 1–10.

## 1. Random commit mode

```bash
python code/main.py 2025-01-01 2025-12-31 1 10
```

Creates between 1 and 10 randomly timed commits per day.

**Skip specific weekdays:**

```bash
python code/main.py 2025-01-01 2025-12-31 1 10 --skip-days Mon Tue
```

**Skip weekends:**

```bash
python code/main.py 2025-01-01 2025-12-31 1 10 --skip-weekends
```

Weekday names are case-insensitive. Full names, abbreviations, and comma-separated names are supported.

## 2. Text mode

Text is converted into a calendar matrix. Each row represents a weekday, and each column represents a week.

**Using 7×7 characters:**

```bash
python code/main.py 2025-01-01 2025-12-31 5 10 --text "LOVE"
```

7×7 characters, 31 weeks with the default letter spacing.

**Using 5×5 characters, skipping weekends:**

```bash
python code/main.py 2025-01-01 2025-12-31 5 10 --text "LOVE" --skip-weekends
```

5×5 characters, 23 weeks with the default letter spacing.

Every filled cell receives a random number of commits between 5 and 10. Empty cells receive no new commits from the script. Text mode requires at least one commit per filled cell and at least three non-skipped weekdays.

The character size adapts to the number of available weekdays. Patterns with fewer than five active rows may be harder to read.

## 3. Write sentences

```bash
python code/main.py 2025-01-01 2025-12-31 5 15 --text "I LOVE YOU" --skip-weekends
```

The script supports all 26 letters, numbers, spaces, and common punctuation. It automatically calculates the required number of weeks and rejects a date range that is too short.

Adjust the spacing with `--letter-gap` and `--word-gap`:

```bash
python code/main.py 2025-01-01 2026-12-31 5 10 --text "HELLO WORLD" --skip-weekends --letter-gap 1 --word-gap 2
```

Use a longer date range for sentences that do not fit within one year.

## 4. Rewrite existing history

Use `--rewrite` to remove all existing commits authored within the specified date range on the current branch and replace them with the new commit pattern.

**Replace existing random commits:**

```bash
python code/main.py 2027-01-01 2027-12-31 10 20 --rewrite
```

**Replace existing commits with a text pattern:**

```bash
python code/main.py 2027-01-01 2027-12-31 5 10 --text "LOVE" --skip-weekends --rewrite
```

The rewrite process:

1. Identifies existing commits by their author dates, including both endpoints of the date range.
2. Displays the number of commits to remove, retain, and create.
3. Asks for confirmation and creates a local backup branch named `backup/rewrite-...`.
4. Rebuilds history with streaming Git import/export where possible, or uses an isolated worktree for conflict-checking replay, retaining commits outside the date range.
5. Generates replacement commits and restores every tracked project file from the original branch tip, other than the generated log. The current branch is replaced only after the new history and file preservation have been verified.
6. Pushes the completed replacement using `--force-with-lease`, unless `--no-push` is supplied.

All old commits in the range are removed, including commits on skipped weekdays and blank text-pattern cells. The final project checkout retains all previously tracked files (including `code/main.py` and `README.md`); only `commit_log.json` is replaced or removed according to the generated history.

**Clear a date range without generating new commits:**

```bash
python code/main.py 2010-01-01 2026-12-31 0 --rewrite
```

The single count `0` means an exact count of zero. If no commits would remain, the script creates a single project snapshot commit at the current date so that the branch remains valid. This is not a generated contribution-art commit.

> **Warning:** `--rewrite` removes real commits as well as generated commits, but preserves tracked project files at the branch tip. Replayed commits may have new hashes, and original signatures are not preserved. Other branches, tags, repositories, and non-commit GitHub contributions are not rewritten. The script refuses affected merge histories, replay conflicts, or remote branch changes not contained in the local history. Use a dedicated contribution-art repository and always preview before rewriting.

**Preview a rewrite without making changes:**

```bash
python code/main.py 2027-01-01 2027-12-31 10 20 --rewrite --dry-run
```

**Skip the confirmation prompt:**

```bash
python code/main.py 2027-01-01 2027-12-31 10 20 --rewrite --yes
```

**Rewrite locally without pushing:**

```bash
python code/main.py 2027-01-01 2027-12-31 10 20 --rewrite --no-push
```

The original history remains available in the local backup branch. If needed, list backup branches using:

```bash
git branch --list "backup/rewrite-*"
```

## 5. Command-line options

| Argument | Description |
| --- | --- |
| `--mode random` | Generate random commits (default) |
| `--mode text` | Explicitly select text mode; requires `--text` |
| `--text "HELLO"` | Generate a text pattern |
| `--skip-days Mon Tue` | Exclude specific weekdays |
| `--skip-weekends` | Exclude Saturday and Sunday |
| `--letter-gap 1` | Blank weeks between letters |
| `--word-gap 3` | Blank weeks between words |
| `--rewrite` | Replace all current-branch commits authored within the date range while preserving project files |
| `--yes` | Skip the rewrite confirmation prompt |
| `--dry-run` | Preview the plan and, for rewrites, existing commits to remove |
| `--no-push` | Create or rewrite commits locally without pushing |
| `--seed 42` | Reproduce random results |
| `--push-every 100` | Push every 100 commits in normal mode; use 0 to push only at the end |
| `--help` | Display all command-line arguments |

Rewrite mode pushes once after the complete replacement history has been built rather than pushing in batches.

## 6. Preview before committing

```bash
python code/main.py 2025-01-01 2025-12-31 5 10 --text "LOVE" --skip-weekends --dry-run
```

Text mode displays the binary matrix, visual pattern, required date range, and total planned commits without modifying the repository.

Combine `--dry-run` with `--rewrite` to see how many existing commits would be removed and retained. Use the same `--seed` in the actual run to reproduce the preview's planned commit counts.

## 7. Historical timezone compatibility

GitHub introduced timezone-aware contribution graphs on March 10, 2014. Earlier commits can appear on the previous calendar day due to historical timezone handling.

To prevent misplaced cells, the script generates commits before March 10, 2014, between 12:00 and 19:59:59 UTC. Later commits can use any time of day.

See [GitHub's timezone-aware contribution graph announcement](https://blog.github.com/news-insights/the-library/timezone-aware-contribution-graphs/).

## Notes

- Contributions from other repositories or branches can interfere with the intended pattern.
- To appear in your GitHub contribution graph, commits must meet GitHub's email and branch attribution requirements.
- Large patterns spanning multiple years are displayed across separate yearly contribution calendars.
- Rewriting history may not immediately clear stale contribution counts on GitHub.
- The script has been tested using temporary Git repositories, including date-range rewrites, full-history replacement, zero-count clearing, project-file preservation, weekday exclusions, matrix generation, backup branches, replay conflicts, and remote divergence. No live GitHub repository was modified.

For more information, see [GitHub's profile contributions reference](https://docs.github.com/en/account-and-profile/reference/profile-contributions-reference).
