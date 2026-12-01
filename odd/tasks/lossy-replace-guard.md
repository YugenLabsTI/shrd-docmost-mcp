# Feature: guard markdown replaces that would lose page structure

Objective: a markdown `replace` on a page with content markdown cannot keep no longer silently flattens it (issue #65).
Branch: `feat/lossy-replace-guard` from `main` (649292b). Delivery: single PR with `Closes #65`. Test runner: `uv run pytest` (unit + contract); integration with `DOCMOST_INTEGRATION=1 uv run pytest -m integration` against the local Docmost from `dev/docmost`.

## Specs

- **S1 — Problem.** Issue #65: "Replacing a page with markdown silently destroys structure that markdown cannot express. Today the only protection is guidance in the tool descriptions ("read it as html and replace it with edited html"); nothing stops an agent from reading a rich page as markdown and writing it back with `replace`." "Writing that text back turns the tabs into plain headings. The text survives, so neither the agent nor the user notices the loss."
- **S2 — Detection.** Issue #65: "Before a `replace` with `format: "markdown"`, detect whether the current page contains nodes that a markdown write would lose". "Detection walks the ProseMirror JSON for a fixed list of node and mark types (for example `tabs`, `columns`, `subpages`, `drawio`, `excalidraw`, `attachment`, `embed`, `mention`, the `comment` mark), kept next to the loss matrix so both change together." "The node list must be maintained per supported Docmost version."
- **S3 — Decision (L3, user; recorded on #65).** "Decision for the open question: warn through the existing replace confirmation. When `DOCMOST_CONFIRM_REPLACE` is on (the default), a markdown `replace` on a page with content that markdown cannot keep asks the user with a message that lists what would be lost; the user decides. When the confirmation is off or the MCP host cannot ask, the replace is refused with `lossy_replace` (`retryable: false`). No new parameter."
- **S4 — Scope limits.** Issue #65: "`append` and `prepend` are not affected: they do not touch existing content." "This narrows an existing write path; it adds no new write."
- **S5 — Inherited constraints.** No AI attribution, no instance data, docs and tool descriptions updated with behavior (README error codes, `update_page` description, server instructions, loss matrix), help text matches; push, PR and merge only with explicit OK.

Assumptions (agent decisions, not user requirements):
- A1: the guard lives in the MCP server's confirmation resolver chain (like `_section_resolvers`, which reads the page before asking); `docmost-client` only gains a pure, exported helper that lists what a markdown write would lose from a page's ProseMirror JSON. `DocmostClient.update_page` keeps its current behavior for library users.
- A2: the error code follows the existing upper-case convention: `LOSSY_REPLACE`, `retryable: false`, with a message telling the agent to read the page as html and replace it with html.
- A3: a page with no lossy content keeps today's flow and confirmation text unchanged.

## Tasks

| ID | Specs | Route | Status | Evidence |
|----|-------|-------|--------|----------|
| T1 | S2 | delegated writer (context backstop: parent session is long) | pending | |
| T2 | S1, S3, S4, S5 | same writer, after T1 | pending | |

T1: `docmost-client` helper (node and mark list for Docmost 0.96.0 and 0.97.0, derived from the loss matrix in `docs/docmost-api-v0.96.0.md` section 5.4 and `docs/docmost-api-v0.97.0.md` section 3), unit tests on real recorded JSON where possible, export and docs.
T2: server resolver check + elicitation message + `LOSSY_REPLACE` error, tests through the MCP tools, README error table, tool description, server instructions.

High-risk: item 2 (a guard on a write path). Independent verifier at the feature's end.

## Log

- **L1 (2026-12-01, user, verbatim):** "Aborda ambos!!" (the flaky integration test, now issue #83, and #65).
- **L2 (2026-12-01):** #65 had an open question (refuse, opt-in parameter, or confirmation). Asked with options; existing confirmation is `DOCMOST_CONFIRM_REPLACE` (default true) via MCP elicitation in `server.py` `_confirmation_resolvers`.
- **L3 (2026-12-01, user, verbatim choice):** "Avisar en la confirmación (Recommended)". #65 and #83 labelled `status:approved` on that answer; decision comment posted on #65.
