#!/usr/bin/env python3
"""Generate random Git commits or calendar text art. Python 3.9+, standard library."""

import argparse
import json
import os
import random
import re
import subprocess
import tempfile
import uuid
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

DAYS = ("Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat")
FULL_DAYS = ("Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday")
ONE_DAY = timedelta(days=1)
TIMEZONE_AWARE_FROM = date(2014, 3, 10)
GIT_COMMAND = ["git", "-c", "core.commitGraph=false", "-c", "maintenance.auto=false", "-c", "gc.auto=0"]

# Each slash separates a row. Fonts support A-Z, 0-9 and common punctuation.
FONT_7 = {
    "A": "01110/10001/10001/11111/10001/10001/10001",
    "B": "11110/10001/10001/11110/10001/10001/11110",
    "C": "01111/10000/10000/10000/10000/10000/01111",
    "D": "11110/10001/10001/10001/10001/10001/11110",
    "E": "11111/10000/10000/11111/10000/10000/11111",
    "F": "11111/10000/10000/11110/10000/10000/10000",
    "G": "01111/10000/10000/10111/10001/10001/01111",
    "H": "10001/10001/10001/11111/10001/10001/10001",
    "I": "11111/00100/00100/00100/00100/00100/11111",
    "J": "00111/00010/00010/00010/10010/10010/01100",
    "K": "10001/10010/10100/11000/10100/10010/10001",
    "L": "10000/10000/10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10101/10001/10001/10001",
    "N": "10001/11001/11001/10101/10011/10011/10001",
    "O": "01110/10001/10001/10001/10001/10001/01110",
    "P": "11110/10001/10001/11110/10000/10000/10000",
    "Q": "01110/10001/10001/10001/10101/10010/01101",
    "R": "11110/10001/10001/11110/10100/10010/10001",
    "S": "01111/10000/10000/01110/00001/00001/11110",
    "T": "11111/00100/00100/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/10001/10001/01010/00100",
    "W": "10001/10001/10001/10101/10101/11011/10001",
    "X": "10001/10001/01010/00100/01010/10001/10001",
    "Y": "10001/10001/01010/00100/00100/00100/00100",
    "Z": "11111/00001/00010/00100/01000/10000/11111",
    "0": "01110/10001/10011/10101/11001/10001/01110",
    "1": "00100/01100/00100/00100/00100/00100/01110",
    "2": "01110/10001/00001/00010/00100/01000/11111",
    "3": "11110/00001/00001/01110/00001/00001/11110",
    "4": "00010/00110/01010/10010/11111/00010/00010",
    "5": "11111/10000/10000/11110/00001/00001/11110",
    "6": "01110/10000/10000/11110/10001/10001/01110",
    "7": "11111/00001/00010/00100/01000/01000/01000",
    "8": "01110/10001/10001/01110/10001/10001/01110",
    "9": "01110/10001/10001/01111/00001/00001/01110",
    "!": "00100/00100/00100/00100/00100/00000/00100",
    "?": "01110/10001/00001/00010/00100/00000/00100",
    ".": "00000/00000/00000/00000/00000/00000/00100",
    ",": "00000/00000/00000/00000/00000/00100/01000",
    "-": "00000/00000/00000/11111/00000/00000/00000",
    "'": "00100/00100/01000/00000/00000/00000/00000",
    ":": "00000/00100/00000/00000/00100/00000/00000",
    "&": "01100/10010/10100/01000/10101/10010/01101",
}

FONT_5 = {
    "A": "01110/10001/11111/10001/10001",
    "B": "11110/10001/11110/10001/11110",
    "C": "01111/10000/10000/10000/01111",
    "D": "11110/10001/10001/10001/11110",
    "E": "11111/10000/11111/10000/11111",
    "F": "11111/10000/11110/10000/10000",
    "G": "01111/10000/10111/10001/01111",
    "H": "10001/10001/11111/10001/10001",
    "I": "11111/00100/00100/00100/11111",
    "J": "00111/00010/00010/10010/01100",
    "K": "10001/10010/11100/10010/10001",
    "L": "10000/10000/10000/10000/11111",
    "M": "10001/11011/10101/10001/10001",
    "N": "10001/11001/10101/10011/10001",
    "O": "01110/10001/10001/10001/01110",
    "P": "11110/10001/11110/10000/10000",
    "Q": "01110/10001/10101/10010/01101",
    "R": "11110/10001/11110/10100/10011",
    "S": "01111/10000/01110/00001/11110",
    "T": "11111/00100/00100/00100/00100",
    "U": "10001/10001/10001/10001/01110",
    "V": "10001/10001/10001/01010/00100",
    "W": "10001/10001/10101/11011/10001",
    "X": "10001/01010/00100/01010/10001",
    "Y": "10001/01010/00100/00100/00100",
    "Z": "11111/00010/00100/01000/11111",
    "0": "01110/10011/10101/11001/01110",
    "1": "00100/01100/00100/00100/01110",
    "2": "01110/10001/00010/01000/11111",
    "3": "11110/00001/01110/00001/11110",
    "4": "00110/01010/10010/11111/00010",
    "5": "11111/10000/11110/00001/11110",
    "6": "01110/10000/11110/10001/01110",
    "7": "11111/00010/00100/01000/01000",
    "8": "01110/10001/01110/10001/01110",
    "9": "01110/10001/01111/00001/01110",
    "!": "00100/00100/00100/00000/00100",
    "?": "01110/10001/00010/00000/00100",
    ".": "00000/00000/00000/00000/00100",
    ",": "00000/00000/00000/00100/01000",
    "-": "00000/00000/11111/00000/00000",
    "'": "00100/01000/00000/00000/00000",
    ":": "00000/00100/00000/00100/00000",
    "&": "01100/10100/01100/10010/01101",
}


def git(*args, env=None):
    return subprocess.check_output([*GIT_COMMAND, *args], env=env, text=True).strip()


def parse_date(value):
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("Use YYYY-MM-DD.") from exc


def day_index(day):
    """Calendar row: Sunday=0, Saturday=6."""
    return (day.weekday() + 1) % 7


def parse_skip_days(values, skip_weekends=False):
    aliases = {name.lower(): i for i, name in enumerate(DAYS)}
    aliases.update({name.lower(): i for i, name in enumerate(FULL_DAYS)})
    skipped = {0, 6} if skip_weekends else set()
    for value in values or []:
        for token in re.split(r"[,\s]+", value.strip()):
            if not token:
                continue
            if token.lower() not in aliases:
                raise ValueError(f"Invalid weekday: {token!r}; use Sun, Mon, Tue, Wed, Thu, Fri, Sat.")
            skipped.add(aliases[token.lower()])
    return skipped


def glyph(character, height):
    """Return a square glyph, adapted to the number of available weekday rows."""
    if height == 5:
        return FONT_5[character].split("/")
    if height == 7:
        rows = FONT_7[character].split("/")
        # Expand the 5-column source to exactly seven columns.
        columns = (0, 1, 1, 2, 3, 3, 4)
        return ["".join(row[c] for c in columns) for row in rows]
    source = FONT_7 if height == 6 else FONT_5
    rows = source[character].split("/")
    row_indices = [round(i * (len(rows) - 1) / (height - 1)) for i in range(height)]
    column_indices = [round(i * 4 / (height - 1)) for i in range(height)]
    return ["".join(rows[r][c] for c in column_indices) for r in row_indices]


def make_matrix(message, skipped, letter_gap=1, word_gap=3):
    """Return seven calendar rows; each column is one calendar week."""
    message = " ".join(message.upper().split())
    if not message:
        raise ValueError("Text mode requires a nonempty message.")
    active_rows = [row for row in range(7) if row not in skipped]
    height = len(active_rows)
    if height < 3:
        raise ValueError("Text mode needs at least three non-skipped weekdays.")
    unsupported = sorted(set(message) - set(FONT_5) - {" "})
    if unsupported:
        raise ValueError(f"Unsupported characters: {''.join(unsupported)!r}. Use A-Z, 0-9 and common punctuation.")
    compact = [[] for _ in range(height)]
    for index, word in enumerate(message.split()):
        if index:
            for row in compact:
                row.extend([0] * word_gap)
        for char_index, character in enumerate(word):
            if char_index:
                for row in compact:
                    row.extend([0] * letter_gap)
            for row, pixels in zip(compact, glyph(character, height)):
                row.extend(int(pixel) for pixel in pixels)
    width = len(compact[0])
    matrix = [[0] * width for _ in DAYS]
    for row, pixels in zip(active_rows, compact):
        matrix[row] = pixels
    return matrix


def make_random_plan(start, end, min_commit, max_commit, skipped, rng):
    plan = []
    day = start
    while day <= end:
        if day_index(day) not in skipped:
            count = rng.randint(min_commit, max_commit)
            if count:
                plan.append((day, count))
        day += ONE_DAY
    return plan


def make_text_plan(start, end, matrix, min_commit, max_commit, skipped, rng):
    """Map matrix[weekday][week] to actual dates, in chronological order."""
    first_row = min(i for i in range(7) if i not in skipped)
    # Align to Sunday. Only advance a week if the first usable row is before start.
    sunday = start - timedelta(days=day_index(start))
    if sunday + timedelta(days=first_row) < start:
        sunday += timedelta(days=7)
    width = len(matrix[0])
    if not any(any(row) for row in matrix):
        raise ValueError("The selected text contains no visible pixels.")
    last_row = max(i for i in range(7) if i not in skipped)
    last_day = sunday + timedelta(weeks=width - 1, days=last_row)
    if last_day > end:
        raise ValueError(
            f"Text needs {width} weeks, through {last_day.isoformat()}. "
            "Extend end_date or shorten the message."
        )
    plan = [
        (sunday + timedelta(weeks=week, days=row), rng.randint(min_commit, max_commit))
        for week in range(width)
        for row in range(7)
        if matrix[row][week] == 1
    ]
    return plan, sunday, last_day


def print_matrix(matrix, sunday):
    print(f"\nCalendar matrix (first column starts {sunday.isoformat()}):")
    print("1 = commit day, 0 = no generated commits")
    for name, row in zip(DAYS, matrix):
        print(f"{name}: {' '.join(map(str, row))}")
    print("\nVisual preview:")
    for name, row in zip(DAYS, matrix):
        print(f"{name}: {''.join('██' if pixel else '  ' for pixel in row)}")


def random_commit_seconds(day, count, rng):
    """Keep legacy GitHub dates in the same UTC and Pacific calendar day."""
    if day < TIMEZONE_AWARE_FROM:
        # Use midday UTC to avoid the older Pacific-time day boundary.
        window = range(12 * 3600, 20 * 3600)
    else:
        window = range(86400)

    # Keep distinct times when possible. For unusually large legacy counts,
    # allow repeated seconds rather than exceeding the safe time window.
    if count <= len(window):
        return sorted(rng.sample(window, count))
    return sorted(rng.choices(window, k=count))


def execute_plan(plan, rng, no_push=False, push_every=100):
    if not plan:
        print("No commits to create.")
        return
    if git("status", "--porcelain"):
        raise RuntimeError("Git working directory must be clean.")
    repo = Path(git("rev-parse", "--show-toplevel"))
    os.chdir(repo)
    branch = git("branch", "--show-current")
    if not branch:
        raise RuntimeError("You must be on a Git branch.")
    if not no_push:
        git("remote", "get-url", "origin")
    log_file = repo / "commit_log.json"
    total = 0
    last_push = 0
    for day, count in plan:
        midnight = datetime.combine(day, time.min, tzinfo=timezone.utc)
        for index, seconds in enumerate(random_commit_seconds(day, count, rng), 1):
            commit_time = midnight + timedelta(seconds=seconds)
            timestamp = commit_time.isoformat()
            data = {
                "date": day.isoformat(),
                "time": commit_time.strftime("%H:%M:%S"),
                "timestamp": timestamp,
                "commit_number": index,
                "daily_total": count,
                "random_value": rng.randint(1, 1_000_000),
            }
            log_file.write_text(json.dumps(data, indent=4) + "\n", encoding="utf-8")
            env = os.environ.copy()
            env.update(GIT_AUTHOR_DATE=timestamp, GIT_COMMITTER_DATE=timestamp)
            git("add", "--", "commit_log.json")
            git("commit", "--allow-empty", "-m", f"Update log: {timestamp}", env=env)
            total += 1
            print(f"[{datetime.now():%H:%M:%S}] Created commit: {timestamp}", end="\r")
            if not no_push and push_every and total - last_push >= push_every:
                print(f"\nPushing {total - last_push} commits...")
                git("push", "-u", "origin", branch)
                last_push = total
    if not no_push and total > last_push:
        print("\nPushing remaining commits...")
        git("push", "-u", "origin", branch)
    print(f"\nTotal commits created: {total}")


def read_history(start, end):
    """Select commits by their original author calendar date, inclusive."""
    if git("status", "--porcelain"):
        raise RuntimeError("Git working directory must be clean.")
    repo = Path(git("rev-parse", "--show-toplevel"))
    os.chdir(repo)
    branch = git("branch", "--show-current")
    if not branch:
        raise RuntimeError("You must be on a Git branch.")
    head = git("rev-parse", "HEAD")
    records = []
    for line in git("log", "--reverse", "--topo-order",
                    "--format=%H%x00%aI%x00%P%x00%s", head).splitlines():
        sha, authored, parents, subject = line.split("\x00", 3)
        authored_day = date.fromisoformat(authored[:10])
        records.append((sha, authored_day, parents.split(), subject))
    targets = {sha for sha, authored, _, _ in records if start <= authored <= end}
    return repo, branch, head, records, targets


def remote_head_for_rewrite(branch, old_head):
    """Pin the remote tip and refuse to overwrite work absent from local history."""
    ref = f"refs/heads/{branch}"
    result = git("ls-remote", "--heads", "origin", ref)
    if not result:
        return ""
    remote_head = result.split()[0]
    check = subprocess.run([*GIT_COMMAND, "merge-base", "--is-ancestor", remote_head, old_head],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if check.returncode != 0:
        raise RuntimeError("Remote branch has changes not in your local branch. Fetch and reconcile first.")
    return remote_head


def replay_commit(record):
    """Replay a retained commit and preserve its original author/committer dates."""
    sha, _, _, subject = record
    changed = git("diff-tree", "--root", "--no-commit-id", "--name-only", "-r", sha)
    paths = set(changed.splitlines())
    # Generated log commits are independent snapshots. Using the exact file
    # version allows them to survive even when their former parent is removed.
    if subject.startswith("Update log: ") and paths <= {"commit_log.json"} and git(
        "ls-tree", sha, "--", "commit_log.json"
    ):
        git("restore", f"--source={sha}", "--staged", "--worktree", "--", "commit_log.json")
    else:
        git("cherry-pick", "--no-commit", sha)

    name, email, timestamp = git("show", "-s", "--format=%cn%x00%ce%x00%cI", sha).split("\x00", 2)
    env = os.environ.copy()
    # Do not let inherited author overrides alter the original author.
    for key in ("GIT_AUTHOR_NAME", "GIT_AUTHOR_EMAIL", "GIT_AUTHOR_DATE"):
        env.pop(key, None)
    env.update(GIT_COMMITTER_NAME=name, GIT_COMMITTER_EMAIL=email,
               GIT_COMMITTER_DATE=timestamp)
    git("commit", "--allow-empty", "--no-gpg-sign", "-C", sha, env=env)


class FastPathUnavailable(Exception):
    """The history requires the original, conflict-checking replay method."""


def export_commit_records(stream):
    """Read the no-data, linear fast-export stream without loading it in memory."""
    while True:
        line = stream.readline()
        if not line:
            return
        if line in (b"\n", b"done\n") or line.startswith(b"reset "):
            continue
        if not line.startswith(b"commit "):
            raise FastPathUnavailable(f"Unsupported export command: {line[:70]!r}")
        mark = None
        sha = None
        headers = []
        while True:
            line = stream.readline()
            if line.startswith(b"mark "):
                mark = line.split()[1]
            elif line.startswith(b"original-oid "):
                sha = line.split()[1].decode("ascii")
            elif line.startswith((b"author ", b"committer ", b"encoding ")):
                headers.append(line)
            elif line.startswith(b"data "):
                size = int(line.split()[1])
                message = stream.read(size)
                if len(message) != size:
                    raise FastPathUnavailable("Truncated exported commit message.")
                break
            else:
                raise FastPathUnavailable(f"Unsupported commit header: {line[:70]!r}")
        if mark is None or sha is None:
            raise FastPathUnavailable("Export did not provide commit identity.")
        changes = []
        line = stream.readline()
        # Messages without a final newline may be followed by a data delimiter.
        if not message.endswith(b"\n") and line == b"\n":
            line = stream.readline()
        while line not in (b"", b"\n"):
            if line.startswith(b"from "):
                pass  # The parent is rebuilt from the last retained mark.
            elif line.startswith((b"M ", b"D ")):
                changes.append(line)
            else:
                raise FastPathUnavailable(f"Unsupported file operation: {line[:70]!r}")
            line = stream.readline()
        yield sha, mark, headers, message, changes


def is_log_change(line):
    return (line.startswith(b"M ") and line.rstrip(b"\n").split(b" ", 3)[-1] == b"commit_log.json"
            or line == b"D commit_log.json\n")


def write_import_data(stream, data):
    stream.write(b"data %d\n" % len(data))
    stream.write(data)
    if not data.endswith(b"\n"):
        stream.write(b"\n")


def write_import_commit(stream, ref, mark, parent, headers, message, changes):
    stream.write(b"commit " + ref + b"\nmark " + mark + b"\n")
    for header in headers:
        stream.write(header)
    write_import_data(stream, message)
    if parent:
        stream.write(b"from " + parent + b"\n")
    for change in changes:
        stream.write(change)
    stream.write(b"\n")


def fast_generated_rewrite(repo, old_head, base, affected, targets, plan, rng, temporary_branch):
    """Stream the retained linear history and generated commits through fast-import.

    Only drop known generated log commits in this path; ordinary-file deletions
    or dependent edits to the generated log use the conflict-checking fallback.
    """
    all_affected_removed = len(affected) == len(targets)
    if not all_affected_removed and any(
        not r[3].startswith("Update log: ") for r in affected if r[0] in targets
    ):
        raise FastPathUnavailable("Selected history includes non-generated commits.")

    ref = f"refs/heads/{temporary_branch}".encode("ascii")
    parent = base.encode("ascii") if base else None
    highest_mark = 0
    retained_count = 0
    exported_count = 0
    target_count = 0
    subject_by_sha = {r[0]: r[3] for r in affected}
    expected_order = iter(r[0] for r in affected)
    export_range = f"{base}..{old_head}" if base else old_head

    # First validate and stage a complete import stream in a private temporary file.
    # The current branch is never changed if export validation fails.
    with tempfile.TemporaryFile(mode="w+b") as staged:
        if all_affected_removed:
            # No descendant needs replaying, even if the removed commits changed
            # real project files. The original project tree is restored below.
            print(f"Skipping replay of {len(targets):,} removed commits.", flush=True)
        else:
            exporter = subprocess.Popen(
                [*GIT_COMMAND, "fast-export", "--no-data", "--show-original-ids",
                 "--reference-excluded-parents", export_range],
                cwd=repo, stdout=subprocess.PIPE,
            )
            try:
                assert exporter.stdout is not None
                for sha, mark, headers, message, changes in export_commit_records(exporter.stdout):
                    if sha != next(expected_order, None):
                        raise FastPathUnavailable("Export order differs from selected linear history.")
                    exported_count += 1
                    highest_mark = max(highest_mark, int(mark[1:]))
                    generated = subject_by_sha[sha].startswith("Update log: ")
                    log_changes = all(is_log_change(change) for change in changes)
                    if sha in targets:
                        if not generated or not log_changes:
                            raise FastPathUnavailable("A selected commit modifies files other than commit_log.json.")
                        target_count += 1
                    else:
                        if not generated and any(is_log_change(change) for change in changes):
                            raise FastPathUnavailable("An ordinary retained commit changes commit_log.json.")
                        if generated and not changes:
                            raise FastPathUnavailable("A retained generated commit has no file changes.")
                        write_import_commit(staged, ref, mark, parent, headers, message, changes)
                        parent = mark
                        retained_count += 1
                    if exported_count % 10000 == 0:
                        print(f"Scanned {exported_count:,}/{len(affected):,} commits; "
                              f"retained {retained_count:,}.", flush=True)
                if exporter.wait() != 0:
                    raise FastPathUnavailable("git fast-export failed.")
            finally:
                if exporter.poll() is None:
                    exporter.kill()
                exporter.wait()
                if exporter.stdout is not None:
                    exporter.stdout.close()

            if exported_count != len(affected) or target_count != len(targets) or next(expected_order, None) is not None:
                raise FastPathUnavailable("Fast export did not include the expected commits.")

        # Do not import until the entire retained history has been validated.
        # New commits use inline blobs; each generated file is a complete snapshot.
        author_ident = git("var", "GIT_AUTHOR_IDENT").rsplit(" ", 2)[0].encode("utf-8") if plan else b""
        committer_ident = git("var", "GIT_COMMITTER_IDENT").rsplit(" ", 2)[0].encode("utf-8") if plan else b""
        new_total = 0
        for day, count in plan:
            midnight = datetime.combine(day, time.min, tzinfo=timezone.utc)
            for index, seconds in enumerate(random_commit_seconds(day, count, rng), 1):
                stamp = midnight + timedelta(seconds=seconds)
                timestamp = stamp.isoformat()
                data = {
                    "date": day.isoformat(),
                    "time": stamp.strftime("%H:%M:%S"),
                    "timestamp": timestamp,
                    "commit_number": index,
                    "daily_total": count,
                    "random_value": rng.randint(1, 1_000_000),
                }
                blob = (json.dumps(data, indent=4) + "\n").encode("utf-8")
                highest_mark += 1
                mark = b":" + str(highest_mark).encode("ascii")
                raw_date = str(int(stamp.timestamp())).encode("ascii") + b" +0000"
                headers = [b"author " + author_ident + b" " + raw_date + b"\n",
                           b"committer " + committer_ident + b" " + raw_date + b"\n"]
                staged.write(b"commit " + ref + b"\nmark " + mark + b"\n")
                for header in headers:
                    staged.write(header)
                write_import_data(staged, f"Update log: {timestamp}\n".encode("utf-8"))
                if parent:
                    staged.write(b"from " + parent + b"\n")
                staged.write(b"M 100644 inline commit_log.json\n")
                write_import_data(staged, blob)
                staged.write(b"\n")
                parent = mark
                new_total += 1
                if new_total % 1000 == 0:
                    print(f"Prepared {new_total:,} replacement commits.", flush=True)

        if not retained_count and not new_total:
            if not base:
                return None  # The caller creates a project snapshot root.
            git("branch", temporary_branch, base)
        else:
            staged.write(b"done\n")
            staged.seek(0)
            print(f"Importing {retained_count:,} retained and {new_total:,} new commits...", flush=True)
            subprocess.run([*GIT_COMMAND, "fast-import", "--quiet", "--done"],
                           cwd=repo, stdin=staged, check=True)
        return git("rev-parse", f"refs/heads/{temporary_branch}")


def slow_rewrite(repo, old_head, base, retained, plan, rng, temporary_branch):
    """Use Git cherry-pick for non-generated/dependent changes; original stays untouched."""
    temp_parent = Path(tempfile.gettempdir()).resolve()
    if temp_parent == repo or repo in temp_parent.parents:
        temp_parent = repo.parent
    with tempfile.TemporaryDirectory(prefix="contribution-rewrite-", dir=temp_parent) as temp_dir:
        worktree = Path(temp_dir) / "worktree"
        worktree_added = False
        try:
            git("worktree", "add", "--detach", str(worktree), old_head)
            worktree_added = True
            os.chdir(worktree)
            if base:
                git("switch", "-c", temporary_branch, base)
            else:
                git("switch", "--orphan", temporary_branch)
            for index, record in enumerate(retained, 1):
                replay_commit(record)
                if index % 1000 == 0:
                    print(f"Replayed {index:,}/{len(retained):,} retained commits.", flush=True)
            execute_plan(plan, rng, no_push=True)
            return git("rev-parse", "HEAD")
        finally:
            os.chdir(repo)
            if worktree_added:
                try:
                    git("worktree", "remove", "--force", str(worktree))
                except subprocess.CalledProcessError:
                    print(f"Warning: could not remove temporary worktree {worktree}.")


def project_tree_with_generated_log(original_head, replacement_head):
    """Copy every tracked project file from original HEAD, keeping only the new log."""
    with tempfile.TemporaryDirectory(prefix="contribution-index-") as folder:
        env = os.environ.copy()
        env["GIT_INDEX_FILE"] = str(Path(folder) / "index")
        git("read-tree", original_head, env=env)
        log_entry = git("ls-tree", replacement_head, "--", "commit_log.json") if replacement_head else ""
        if log_entry:
            metadata, path = log_entry.split("\t", 1)
            mode, object_type, object_id = metadata.split()
            if object_type != "blob" or path != "commit_log.json":
                raise RuntimeError("Unexpected generated log tree entry.")
            git("update-index", "--add", "--cacheinfo", f"{mode},{object_id},commit_log.json", env=env)
        else:
            git("update-index", "--force-remove", "--", "commit_log.json", env=env)
        return git("write-tree", env=env)


def replace_commit_tree(commit_sha, tree_sha):
    """Replace the tip snapshot without changing its dates, parents or message."""
    current_tree = git("rev-parse", f"{commit_sha}^{{tree}}")
    if current_tree == tree_sha:
        return commit_sha
    raw = subprocess.check_output([*GIT_COMMAND, "cat-file", "commit", commit_sha])
    headers, separator, message = raw.partition(b"\n\n")
    if not separator:
        raise RuntimeError("Could not parse replacement commit.")
    # The original signature would be invalid if the tree changes.
    result = []
    skip_signature = False
    for line in headers.split(b"\n"):
        if line.startswith(b"tree "):
            result.append(b"tree " + tree_sha.encode("ascii"))
            skip_signature = False
        elif line.startswith((b"gpgsig ", b"gpgsig-sha256 ")):
            skip_signature = True
        elif line.startswith(b" ") and skip_signature:
            continue
        else:
            if not line.startswith(b" "):
                skip_signature = False
            result.append(line)
    rewritten = b"\n".join(result) + b"\n\n" + message
    return subprocess.check_output(
        [*GIT_COMMAND, "hash-object", "-t", "commit", "-w", "--stdin"], input=rewritten
    ).decode("ascii").strip()


def preserve_project_files(original_head, replacement_head, temporary_branch):
    """Keep the project checkout intact even after all prior commits are removed."""
    tree = project_tree_with_generated_log(original_head, replacement_head)
    if replacement_head is None:
        # A Git branch must point to a commit. With no retained or requested
        # commits, create one real snapshot root with the current date.
        snapshot = git("commit-tree", tree, "-m", "Preserve project files after rewrite")
        git("branch", temporary_branch, snapshot)
        return snapshot

    corrected = replace_commit_tree(replacement_head, tree)
    if corrected != replacement_head:
        git("update-ref", f"refs/heads/{temporary_branch}", corrected, replacement_head)
    return corrected


def rewrite_history(start, end, plan, rng, no_push=False, dry_run=False, yes=False,
                    push_every=100):
    repo, branch, old_head, records, targets = read_history(start, end)
    print(f"\nRewrite range: {start} through {end} (inclusive)")
    print(f"Existing commits to remove from {branch}: {len(targets)}")
    print(f"Existing commits to retain: {len(records) - len(targets)}")
    print(f"New commits to create: {sum(count for _, count in plan)}")

    if not targets:
        print("No matching history to remove.")
        if not dry_run:
            execute_plan(plan, rng, no_push, push_every)
        else:
            print("Dry run: no changes made.")
        return

    first = next(i for i, record in enumerate(records) if record[0] in targets)
    affected = records[first:]
    if any(len(record[2]) > 1 for record in affected):
        raise RuntimeError("The affected history contains merge commits; refusing to flatten it.")
    retained = [record for record in affected if record[0] not in targets]
    base = records[first - 1][0] if first else None
    needs_snapshot = not base and not retained and not plan
    print("All tracked project files at the original branch tip will be preserved (except the generated log).")
    if needs_snapshot:
        print("NOTE: no commits would remain. One project snapshot commit will be created at the current date.")
    print("WARNING: all commits in the date range will be removed, including non-generated commits.")
    for sha, authored, _, subject in [r for r in records if r[0] in targets][:5]:
        print(f"  Remove {sha[:10]} {authored}: {subject}")
    if len(targets) > 5:
        print(f"  ... and {len(targets) - 5} more.")
    if dry_run:
        print("Dry run: no changes made.")
        return

    if not yes:
        try:
            confirmed = input("Type REWRITE to continue: ").strip() == "REWRITE"
        except EOFError:
            confirmed = False
        if not confirmed:
            print("Rewrite cancelled; no changes made.")
            return

    remote_head = None if no_push else remote_head_for_rewrite(branch, old_head)
    token = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:8]
    backup = f"backup/rewrite-{token}"
    temporary_branch = f"rewrite-work/{token}"
    git("branch", backup, old_head)
    print(f"Backup branch created: {backup}")

    installed = False
    try:
        try:
            print("Attempting fast streaming rewrite...", flush=True)
            new_head = fast_generated_rewrite(repo, old_head, base, affected, targets,
                                              plan, rng, temporary_branch)
        except FastPathUnavailable as reason:
            print(f"Fast path unavailable: {reason}")
            print("Using conflict-checking replay instead; this can take longer.", flush=True)
            new_head = slow_rewrite(repo, old_head, base, retained, plan, rng, temporary_branch)
        os.chdir(repo)
        new_head = preserve_project_files(old_head, new_head, temporary_branch)
        # Independently verify that no tracked project file was changed or lost.
        diff = git("diff", "--name-only", old_head, new_head, "--", ".", ":(exclude)commit_log.json")
        if diff:
            raise RuntimeError(f"Project preservation check failed: {diff}")
        current_branch = git("branch", "--show-current")
        current_head = git("rev-parse", "HEAD")
        current_status = git("status", "--porcelain")
        if current_branch != branch or current_head != old_head or current_status:
            raise RuntimeError(
                f"Original branch or working tree changed during rewrite; stopping. "
                f"Branch: {current_branch}; HEAD: {current_head}; status: {current_status}"
            )
        git("reset", "--hard", new_head)
        installed = True
    except (subprocess.CalledProcessError, RuntimeError, OSError) as exc:
        raise RuntimeError(
            f"Rewrite failed. Backup: {backup}. "
            f"{'Replacement was installed locally.' if installed else 'Original branch was not intentionally changed.'} "
            f"Details: {exc}"
        ) from exc
    finally:
        os.chdir(repo)
        if git("branch", "--list", temporary_branch):
            try:
                git("branch", "-D", temporary_branch)
            except subprocess.CalledProcessError:
                print(f"Warning: could not remove temporary branch {temporary_branch}.")

    if not no_push:
        ref = f"refs/heads/{branch}"
        try:
            git("push", f"--force-with-lease={ref}:{remote_head}", "-u", "origin", f"{ref}:{ref}")
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(
                f"Rewrite installed locally, but remote push failed. "
                f"Remote may have changed. Backup: {backup}. Do not use plain --force."
            ) from exc

    print(f"\nRewrite complete: {len(targets)} old commits removed; "
          f"{sum(count for _, count in plan)} new commits created.")
    print("All tracked project files preserved.")
    if needs_snapshot:
        print("One project snapshot commit created to keep the branch valid.")
    print(f"Original history retained locally in {backup}")
    if no_push:
        print("Remote was not modified.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("start_date", nargs="?", type=parse_date, default=date(2021, 3, 13))
    parser.add_argument("end_date", nargs="?", type=parse_date, default=date(2025, 1, 18))
    parser.add_argument("min_commit", nargs="?", type=int, default=None,
                        help="Minimum commits per day, or exact count if MAX is omitted.")
    parser.add_argument("max_commit", nargs="?", type=int, default=None,
                        help="Maximum commits per day. Defaults to MIN when MIN is supplied.")
    parser.add_argument("--mode", choices=["random", "text"], help="Default: random, or text if --text is supplied.")
    parser.add_argument("--text", help='Text to draw, e.g. --text "I LOVE PYTHON".')
    parser.add_argument("--skip-days", nargs="+", action="extend", default=[], metavar="DAY",
                        help="Weekdays to skip; spaces or commas accepted.")
    parser.add_argument("--skip-weekends", action="store_true", help="Skip Saturday and Sunday.")
    parser.add_argument("--letter-gap", type=int, default=1, help="Blank weeks between letters.")
    parser.add_argument("--word-gap", type=int, default=3, help="Blank weeks between words.")
    parser.add_argument("--seed", type=int, help="Reproduce the same random plan.")
    parser.add_argument("--dry-run", action="store_true", help="Preview only; no Git changes or push.")
    parser.add_argument("--no-push", action="store_true", help="Create local commits without pushing.")
    parser.add_argument("--rewrite", action="store_true",
                        help="Replace ALL commits authored in the inclusive date range; preserve tracked project files.")
    parser.add_argument("--yes", action="store_true",
                        help="Skip the interactive confirmation for --rewrite.")
    parser.add_argument("--push-every", type=int, default=100,
                        help="Push after this many commits; 0 means push only at the end.")
    args = parser.parse_args()
    if args.min_commit is None:
        args.min_commit = 1
        args.max_commit = 10
    elif args.max_commit is None:
        args.max_commit = args.min_commit
    mode = args.mode or ("text" if args.text is not None else "random")

    try:
        if args.start_date > args.end_date:
            raise ValueError("Start date must be before or equal to end date.")
        if not 0 <= args.min_commit <= args.max_commit <= 86400:
            raise ValueError("Require 0 <= min_commit <= max_commit <= 86400.")
        if args.letter_gap < 0 or args.word_gap < 1:
            raise ValueError("Use letter-gap >= 0 and word-gap >= 1.")
        if args.push_every < 0:
            raise ValueError("push-every must be nonnegative.")
        skipped = parse_skip_days(args.skip_days, args.skip_weekends)
        rng = random.Random(args.seed)
        if mode == "text":
            if args.text is None:
                raise ValueError("Text mode requires --text.")
            if args.min_commit < 1:
                raise ValueError("Text mode requires min_commit >= 1 so every 1 pixel has commits.")
            matrix = make_matrix(args.text, skipped, args.letter_gap, args.word_gap)
            plan, sunday, last_day = make_text_plan(
                args.start_date, args.end_date, matrix, args.min_commit, args.max_commit, skipped, rng
            )
            print(f"Text: {args.text.upper()} | Width: {len(matrix[0])} weeks")
            if len(skipped) > 2:
                print("Note: fewer than five active rows can make letters harder to read.")
            if len(matrix[0]) > 53:
                print("Note: text spans more than a typical one-year calendar view.")
            print_matrix(matrix, sunday)
            print(f"Pattern ends by: {last_day.isoformat()}")
        else:
            if args.text is not None:
                raise ValueError("--text cannot be combined with --mode random.")
            plan = make_random_plan(args.start_date, args.end_date, args.min_commit, args.max_commit, skipped, rng)

        print(f"Skipped weekdays: {', '.join(DAYS[i] for i in sorted(skipped)) or 'None'}")
        print(f"Commit days: {len(plan)} | Planned commits: {sum(count for _, count in plan)}")
        if plan:
            print(f"First/last commit day: {plan[0][0]} / {plan[-1][0]}")
        if args.rewrite:
            rewrite_history(args.start_date, args.end_date, plan, rng,
                            no_push=args.no_push, dry_run=args.dry_run, yes=args.yes,
                            push_every=args.push_every)
        elif args.dry_run:
            print("Dry run: no commits created or pushed.")
        else:
            execute_plan(plan, rng, args.no_push, args.push_every)
    except (ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    except subprocess.CalledProcessError as exc:
        parser.exit(1, f"Git command failed: {exc}\nSome local commits may already have been created.\n")


if __name__ == "__main__":
    main()