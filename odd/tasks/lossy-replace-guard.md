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
- A1 (revised, L5): the guard lives in the MCP server's confirmation resolver chain (like `_section_resolvers`, which reads the page before asking), and the pure helper that lists what a markdown write would lose lives in the server package too (`yugen_docmost_mcp.markdown_loss`). `docmost-client` is unchanged, so `DocmostClient.update_page` keeps its behavior for library users.
- A2: the error code follows the existing upper-case convention: `LOSSY_REPLACE`, `retryable: false`, with a message telling the agent to read the page as html and replace it with html.
- A3: a page with no lossy content keeps today's flow and confirmation text unchanged.

## Tasks

| ID | Specs | Route | Status | Evidence |
|----|-------|-------|--------|----------|
| T1 | S2 | delegated writer (context backstop: parent session is long) | done | 4c72730, L4-L5 |
| T2 | S1, S3, S4, S5 | same writer, after T1 | done | f5c7a8c, L4-L5 |

T1: `docmost-client` helper (node and mark list for Docmost 0.96.0 and 0.97.0, derived from the loss matrix in `docs/docmost-api-v0.96.0.md` section 5.4 and `docs/docmost-api-v0.97.0.md` section 3), unit tests on real recorded JSON where possible, export and docs.
T2: server resolver check + elicitation message + `LOSSY_REPLACE` error, tests through the MCP tools, README error table, tool description, server instructions.

High-risk: item 2 (a guard on a write path). Independent verifier at the feature's end.

## Log

- **L1 (2026-12-01, user, verbatim):** "Aborda ambos!!" (the flaky integration test, now issue #83, and #65).
- **L2 (2026-12-01):** #65 had an open question (refuse, opt-in parameter, or confirmation). Asked with options; existing confirmation is `DOCMOST_CONFIRM_REPLACE` (default true) via MCP elicitation in `server.py` `_confirmation_resolvers`.
- **L3 (2026-12-01, user, verbatim choice):** "Avisar en la confirmación (Recommended)". #65 and #83 labelled `status:approved` on that answer; decision comment posted on #65.
- **L4 (2026-12-01, writer):** T1+T2 implemented with tests first. T1 RED `ImportError` then 33 passed; T2 RED 13 failed / 84 passed, GREEN 97 passed; 8 tests pinning today's behavior passed before and after. Types checked: nodes `tabs`, `columns`, `subpages`, `transclusionSource`, `transclusionReference`, `base`, `drawio`, `excalidraw`, `attachment`, `embed`, `youtube`, `video`, `integrationCard`, `pageBreak`, `status`, `mention`, `integrationMention`; marks `comment`, `textStyle` (with `color`), `highlight`, `underline`, `subscript`, `superscript` (verified in Docmost v0.97.0 editor-ext and Tiptap 3.31.3 source; none appear in the recorded fixtures). Not detected: tables (incl. merged cells, widths, cell colors), images, callouts, details, task items, block attributes; `audio` and `pdf` are not in the loss matrix. A confirmed replace reads the page as json once per elicitation round.
- **L5 (2026-12-01, parent):** Moved the helper from `docmost-client` into the server package before committing: the server requires `docmost-client>=0.1.2`, which has no `markdown_losses`, so upgrading only the server would fail with `ImportError`, and the floor cannot require an unreleased client (`test_workspace_dependencies_accept_the_current_version`). Suite 747 passed, 28 skipped; ruff, format, pyright clean. Commits 4c72730 (helper), f5c7a8c (guard). Assess: high, review due (item 2 escalated). Independent verifier launched.
- **L6 (2026-12-01):** Independent verifier: no blockers; S1-S5, A2-A3 met; 108 head-vs-base scenarios identical where specs require; advisories on hint wording (fixed in 7b91c47). Native review (lenses risk, reliability; granted by the user "Revisar este cambio"): approved and acknowledged (lineage review-5e2206448273a574). Findings: WARNING losses can change between the check and the write; SUGGESTION tie the json read to the caller's `expected_updated_at`; SUGGESTION only `DocmostError` is caught in the precheck (same as `_section_resolvers` at base, left as is). Fixed the first two: the precheck refuses with `STALE_PAGE` when the page's `updated_at` differs from `expected_updated_at`, so the losses asked about are those of the version the agent read (RED 2 failed, GREEN 749 passed).
