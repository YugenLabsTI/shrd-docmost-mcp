"""Fail a pull request whose title is not a Conventional Commit.

Pull requests are squash-merged and the squash commit is the pull request title, so the
title is the changelog entry and decides the next version (see CONTRIBUTING.md). Runs from
the default branch (workflow ``pr-title.yml``) and reads the title from ``PR_TITLE`` as
data. Standard library only, so the runner needs no install.
"""

import os
import re
import sys

# The types CONTRIBUTING.md lists; an optional lower-case scope; ``!`` marks a breaking
# change; then ": " and a description.
TYPES = (
    "build",
    "chore",
    "ci",
    "deps",
    "docs",
    "feat",
    "fix",
    "perf",
    "refactor",
    "revert",
    "style",
    "test",
)
# One line only. GitHub's "Revert" button title (Revert "...") does not match: release-please
# cannot parse it and drops the commit, so a revert is titled `revert: ...`.
CONVENTIONAL = re.compile(rf"(?:{'|'.join(TYPES)})(?:\([a-z0-9._/-]+\))?!?: \S[^\r\n]*")
HOW_TO_TITLE = (
    "Write the title as a Conventional Commit, for example:\n"
    "  fix(client): retry a read after a rate limit\n"
    "  feat(mcp)!: rename the search tool   (! marks a breaking change)\n"
    '  revert: feat(mcp): add a page history tool   (not GitHub\'s Revert "...")\n'
    f"Types: {', '.join(TYPES)}. The title becomes the changelog entry; see "
    "CONTRIBUTING.md. Edit the title and this check runs again."
)


def check(title: str) -> tuple[bool, str]:
    """Whether the title is a Conventional Commit, and the reason to show."""
    if CONVENTIONAL.fullmatch(title):
        return True, f"Title: {title}"
    return False, f"The pull request title is not a Conventional Commit: {title!r}\n{HOW_TO_TITLE}"


def main() -> int:
    ok, message = check(os.environ.get("PR_TITLE", "").strip())
    sys.stdout.write(message + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
