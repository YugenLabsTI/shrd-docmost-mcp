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
CONVENTIONAL = re.compile(rf"^(?:{'|'.join(TYPES)})(?:\([a-z0-9._/-]+\))?!?: \S")
# The title GitHub's "Revert" button gives a pull request; release-please reads it as a
# revert of the quoted commit.
GITHUB_REVERT = re.compile(r'^Revert ".+"$')
HOW_TO_TITLE = (
    "Write the title as a Conventional Commit, for example:\n"
    "  fix(client): retry a read after a rate limit\n"
    "  feat(mcp)!: rename the search tool   (! marks a breaking change)\n"
    f"Types: {', '.join(TYPES)}. The title becomes the changelog entry; see "
    "CONTRIBUTING.md. Edit the title and this check runs again."
)


def check(title: str) -> tuple[bool, str]:
    """Whether the title is a Conventional Commit, and the reason to show."""
    if CONVENTIONAL.match(title) or GITHUB_REVERT.match(title):
        return True, f"Title: {title}"
    return False, f"The pull request title is not a Conventional Commit: {title!r}\n{HOW_TO_TITLE}"


def main() -> int:
    ok, message = check(os.environ.get("PR_TITLE", "").strip())
    sys.stdout.write(message + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
