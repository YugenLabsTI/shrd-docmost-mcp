"""The pull request title check accepts Conventional Commits only."""

import importlib.util
import re
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / ".github/scripts/check_pr_title.py"
_spec = importlib.util.spec_from_file_location("check_pr_title", SCRIPT)
assert _spec is not None
assert _spec.loader is not None
check_pr_title = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_pr_title)


@pytest.mark.parametrize(
    "title",
    [
        "feat(mcp): ask before a markdown replace that would lose content",
        "fix(client): retry a read after a rate limit",
        "feat(mcp)!: rename the search tool",
        "feat!: drop Docmost 0.96.0",
        "docs: explain squash merges",
        "build(deps): bump the python group across 1 directory with 2 updates",
        "build(deps): bump redis from 8 to 8 in /dev/docmost",
        "chore: release main",
        "ci(release): keep the README install pin in sync",
        "revert: feat(mcp): add a page history tool",
    ],
)
def test_conventional_titles_pass(
    title: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PR_TITLE", title)

    assert check_pr_title.main() == 0
    assert title in capsys.readouterr().out


@pytest.mark.parametrize(
    "title",
    [
        "",
        "Support Docmost 0.97.0",
        "feature(mcp): add a tool",
        "feat(MCP): add a tool",
        "feat(mcp):add a tool",
        "feat(mcp):  ",
        "feat (mcp): add a tool",
        "Feat: add a tool",
        "wip",
        "Revert feat(mcp): add a page history tool",
        # GitHub's Revert button title: release-please cannot parse it and drops the commit.
        'Revert "feat(mcp): add a page history tool"',
        # A footer smuggled into the title would not reach the changelog either.
        "fix: x\n\nRelease-As: 9.0.0",
        "fix: x\nsecond line",
    ],
)
def test_other_titles_fail_with_how_to_fix_them(
    title: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PR_TITLE", title)

    assert check_pr_title.main() == 1
    out = capsys.readouterr().out
    assert "not a Conventional Commit" in out
    assert "fix(client): retry a read after a rate limit" in out
    assert "CONTRIBUTING.md" in out


def test_surrounding_whitespace_is_ignored(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PR_TITLE", "  fix: trim the title \n")

    assert check_pr_title.main() == 0


def test_a_missing_title_fails(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.delenv("PR_TITLE", raising=False)

    assert check_pr_title.main() == 1


def test_the_types_are_the_ones_contributing_lists() -> None:
    contributing = (Path(__file__).resolve().parent.parent / "CONTRIBUTING.md").read_text()
    table = contributing.split("| Type | Releases |", 1)[1].split("\n\n", 1)[0]
    listed = set(re.findall(r"`([a-z]+)!?:`", table))

    assert listed == set(check_pr_title.TYPES)
    for kind in check_pr_title.TYPES:
        assert check_pr_title.check(f"{kind}: something")[0]
