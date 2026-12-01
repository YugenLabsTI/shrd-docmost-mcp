"""MCP server wiring: tool registration, error mapping, and the compatibility gate."""

import dataclasses
import functools
import json
import logging
import time
import uuid
from collections.abc import AsyncGenerator, Awaitable, Callable, Sequence
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from typing import Annotated, Any, Literal, ParamSpec, TypeVar, cast

import anyio
from mcp.server.elicitation import AcceptedElicitation, ElicitationResult
from mcp.server.mcpserver import Context, Elicit, MCPServer, Resolve
from mcp_types import ClientCapabilities, ElicitationCapability, ToolAnnotations
from pydantic import AwareDatetime, BaseModel, BeforeValidator, ConfigDict, Field

from docmost_client import (
    DocmostError,
    InvalidRequestError,
    PageBusyError,
    StalePageError,
    UnsupportedVersionError,
)
from docmost_client.settings import DEFAULT_BUSY_WINDOW_SECONDS
from yugen_docmost_mcp._version import __version__
from yugen_docmost_mcp.audit import WRITE_TOOLS, AuditLog, read_events, summarize
from yugen_docmost_mcp.errors import (
    AuditUnavailableError,
    ConfirmationDeclinedError,
    ConfirmationUnavailableError,
    LossyReplaceError,
)
from yugen_docmost_mcp.markdown_loss import markdown_losses
from yugen_docmost_mcp.ports import WikiCommenter, WikiMover, WikiReader, WikiWriter
from yugen_docmost_mcp.prompts import BUILTIN_PROMPTS, PromptSpec, register_prompts
from yugen_docmost_mcp.resources import register_resources
from yugen_docmost_mcp.results import (
    AuditSummaryResult,
    ChildItem,
    ChildrenResult,
    CommentItem,
    CommentsResult,
    OutlineResult,
    PageContent,
    PageInfo,
    RecentPageItem,
    RecentPagesResult,
    SearchHitItem,
    SearchResult,
    SpaceItem,
    SpacesResult,
    error_result,
)

logger = logging.getLogger("yugen_docmost_mcp")

P = ParamSpec("P")
R = TypeVar("R")

Format = Literal["markdown", "html", "json"]


def _null_to_empty(value: object) -> object:
    return "" if value is None else value


# Optional text argument: "" means "not given", and an explicit JSON null is accepted as
# "". The annotation must stay plain `str` for the SDK not to JSON-decode the value
# (see _decode), so null handling lives in a validator instead of `str | None`.
OptionalText = Annotated[str, BeforeValidator(_null_to_empty)]
Operation = Literal["append", "prepend", "replace"]

_READ = ToolAnnotations(read_only_hint=True, open_world_hint=False)
_CREATE = ToolAnnotations(
    read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False
)
# Same values as _CREATE today; kept separate because comments are a distinct permission
# (DOCMOST_ALLOW_COMMENTS) whose hints may diverge from page creation.
_COMMENT = ToolAnnotations(
    read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False
)
_UPDATE = ToolAnnotations(
    read_only_hint=False, destructive_hint=True, idempotent_hint=False, open_world_hint=False
)
# A move changes no content and can be undone by moving the page back.
_MOVE = ToolAnnotations(
    read_only_hint=False, destructive_hint=False, idempotent_hint=False, open_world_hint=False
)

_ERRORS = (
    "On failure the result has is_error=true and "
    '{"error": {"code", "message", "retryable"}} (arguments that break the input schema '
    "get a plain error message instead). Codes: "
)

INSTRUCTIONS = """\
Unofficial MCP server for a self-hosted Docmost wiki (Community Edition).

Workflow:
1. Find pages with `search` (full text), browse with `list_spaces` then `list_children`, or
   see what changed lately with `list_recent_pages`.
2. Read a page with `get_page` before quoting or changing it; its `updated_at` identifies
   the version you read. Use the `id` values returned by these tools; slugs also work
   where noted.
3. {write_hint}
4. {comment_hint}

Formats: read as markdown to understand a page. Write markdown for new prose. To rewrite a
rich page (tables, comments, mentions, diagrams, colors, tabs), read it as html and replace
it with edited html: markdown would drop those elements or flatten tabs into headings.

Results only cover the spaces this server is allowed to access. Errors carry a stable
`code`; when `retryable` is true, wait or re-read and try again."""

_WRITE_HINT = (
    "Writes: `create_page` adds a page; to change one section, use `get_page_outline` then "
    "`edit_section`; `update_page` changes a whole page and requires the "
    "`updated_at` you read, so concurrent edits are not overwritten. Prefer append or "
    "prepend; use replace only when asked to rewrite the page."
)
_COMMENT_HINT = (
    "Comments: `list_comments` reads a page's discussion; `add_comment` adds a comment or a "
    "reply. Prefer a comment over editing when proposing a change someone should review."
)
_NO_COMMENT_HINT = (
    "Comments: `list_comments` reads a page's discussion; this server cannot add comments."
)
_CONFIRM_HINT = " A `replace` asks the user to confirm first; if they decline, nothing is written."
_LOSSY_HINT = (
    " A markdown `replace` of a page with content markdown cannot keep (see Formats) is "
    "refused with `LOSSY_REPLACE` unless the user is asked and accepts the loss."
)
_MOVE_HINT = (
    " To reorganize, `move_page` moves a page under another parent (or to the space root) "
    "within its space; it also requires the `updated_at` you read."
)
_READ_ONLY_HINT = (
    "This server is read-only: it cannot create or change pages. Tell the user if a change "
    "is needed."
)


class CompatibilityGate:
    """Checks the Docmost version once, before the first tool runs."""

    def __init__(self, reader: WikiReader) -> None:
        self._reader = reader
        self._lock = anyio.Lock()
        self._done = False
        self._failure: UnsupportedVersionError | None = None

    async def ensure(self) -> None:
        """Raise UnsupportedVersionError (cached) or a transient error (retried next call)."""
        async with self._lock:
            if self._failure is not None:
                raise self._failure
            if self._done:
                return
            try:
                report = await self._reader.check_compatibility()
            except UnsupportedVersionError as exc:
                self._failure = exc
                raise
            if report.status != "supported":
                logger.warning(
                    "Docmost version %s is %s; tested versions: %s",
                    report.docmost_version or "unknown",
                    report.status,
                    ", ".join(report.supported_versions),
                )
            self._done = True


def build_server(
    reader: WikiReader,
    writer: WikiWriter | None,
    *,
    commenter: WikiCommenter | None = None,
    mover: WikiMover | None = None,
    audit: AuditLog | None = None,
    expose_audit: bool = False,
    confirm_replace: bool = True,
    prompts: Sequence[PromptSpec] = BUILTIN_PROMPTS,
    on_shutdown: Callable[[], Awaitable[None]] | None = None,
) -> MCPServer:
    """Build the MCP server.

    Page write tools are registered only with ``writer``, and ``add_comment`` only with
    ``commenter``. With ``confirm_replace``, a replace asks the user to confirm first.
    """
    write_hint = _READ_ONLY_HINT
    if writer is not None:
        write_hint = _WRITE_HINT + (_CONFIRM_HINT if confirm_replace else "") + _LOSSY_HINT
        write_hint += _MOVE_HINT if mover is not None else ""
    instructions = INSTRUCTIONS.format(
        write_hint=write_hint,
        comment_hint=_NO_COMMENT_HINT if commenter is None else _COMMENT_HINT,
    )

    @asynccontextmanager
    async def lifespan(_: MCPServer[Any]) -> AsyncGenerator[None]:
        try:
            yield
        finally:
            if on_shutdown is not None:
                await on_shutdown()

    server: MCPServer[Any] = MCPServer(
        name="yugen-docmost-mcp",
        title="Docmost (unofficial)",
        version=__version__,
        instructions=instructions,
        lifespan=lifespan,
    )
    gate = ToolGuard(CompatibilityGate(reader), audit)
    _register_read_tools(server, reader, gate)
    register_resources(server, reader, gate.ensure)
    register_prompts(server, prompts)
    if commenter is not None:
        _register_comment_tool(server, commenter, gate)
    if writer is not None:
        _register_write_tools(server, writer, reader, gate, confirm_replace)
    if mover is not None:
        _register_move_tool(server, mover, gate)
    if audit is not None and expose_audit:
        _register_audit_tool(server, audit, gate)
    return server


class ToolGuard:
    """What runs around every tool call: the compatibility gate and the audit log."""

    def __init__(self, gate: CompatibilityGate, audit: AuditLog | None) -> None:
        self.gate = gate
        self.audit = audit

    async def ensure(self) -> None:
        await self.gate.ensure()


def _guarded(gate: ToolGuard, fn: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
    """Run the compatibility gate first, audit the call, and type client errors."""
    tool = fn.__name__

    @functools.wraps(fn)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        audit = gate.audit if gate.audit is not None and gate.audit.wants(tool) else None
        call = uuid.uuid4().hex[:12]
        began = time.monotonic()

        def finish(outcome: Literal["ok", "error"], code: str | None, page: str | None) -> None:
            if audit is not None:
                elapsed = int((time.monotonic() - began) * 1000)
                audit.finished(
                    call, tool, kwargs, outcome=outcome, code=code, duration_ms=elapsed,
                    result_page_id=page,
                )  # fmt: skip

        try:
            if audit is not None and tool in WRITE_TOOLS:
                # Fails closed: a write that cannot be recorded is not made.
                audit.started(call, tool, kwargs)
            await gate.ensure()
            result = await fn(*args, **kwargs)
        except DocmostError as exc:
            finish("error", exc.code, None)
            # The SDK passes a returned CallToolResult through unchanged.
            return cast(R, error_result(exc))
        except Exception:
            finish("error", "INTERNAL", None)
            raise
        finish("ok", None, _page_of(tool, result))
        return result

    return wrapper


def _page_of(tool: str, result: object) -> str | None:
    """The page a write produced or changed, for the audit log."""
    name = "page_id" if tool == "add_comment" else "id"
    value = getattr(result, name, None) if tool in WRITE_TOOLS else None
    return value if isinstance(value, str) else None


def _register_read_tools(server: MCPServer[Any], reader: WikiReader, gate: ToolGuard) -> None:
    async def search(
        query: Annotated[str, Field(description="Words to find in page titles and text.")],
        space: Annotated[OptionalText, Field(description="Limit to one space (slug or id).")] = "",
        limit: Annotated[int, Field(ge=1, le=50, description="Maximum hits (1-50).")] = 10,
        offset: Annotated[int, Field(ge=0, description="Hits to skip, for paging.")] = 0,
        title_only: Annotated[bool, Field(description="Match titles only.")] = False,
    ) -> SearchResult:
        results = await reader.search(
            query, space=space or None, limit=limit, offset=offset, title_only=title_only
        )
        return SearchResult(
            hits=[SearchHitItem.of(hit) for hit in results.hits],
            next_offset=results.next_offset,
        )

    async def list_spaces(
        query: Annotated[
            OptionalText, Field(description="Filter by space name or description.")
        ] = "",
        limit: Annotated[int, Field(ge=1, le=100, description="Page size (1-100).")] = 20,
        cursor: Annotated[
            OptionalText, Field(description="next_cursor from a previous call.")
        ] = "",
    ) -> SpacesResult:
        page = await reader.list_spaces(limit=limit, cursor=cursor or None, query=query or None)
        return SpacesResult(
            spaces=[SpaceItem.of(space) for space in page.items], next_cursor=page.next_cursor
        )

    async def get_page(
        page_id: Annotated[str, Field(description="Page id or slug id (from search or URLs).")],
        format: Annotated[
            Format, Field(description="markdown (default), html, or json (ProseMirror).")
        ] = "markdown",
    ) -> PageContent:
        return PageContent.of(await reader.get_page(page_id, format=format))

    async def list_children(
        space: Annotated[
            OptionalText, Field(description="Space slug or id: list its top-level pages.")
        ] = "",
        parent_page_id: Annotated[
            OptionalText, Field(description="Page id or slug id: list its child pages.")
        ] = "",
        limit: Annotated[int, Field(ge=1, le=100, description="Page size (1-100).")] = 20,
        cursor: Annotated[
            OptionalText, Field(description="next_cursor from a previous call.")
        ] = "",
    ) -> ChildrenResult:
        page = await reader.list_children(
            space=space or None,
            parent_page_id=parent_page_id or None,
            limit=limit,
            cursor=cursor or None,
        )
        return ChildrenResult(
            pages=[ChildItem.of(child) for child in page.items], next_cursor=page.next_cursor
        )

    async def get_page_outline(
        page_id: Annotated[str, Field(description="Page id or slug id.")],
    ) -> OutlineResult:
        return OutlineResult.of(await reader.get_page_outline(page_id))

    async def list_recent_pages(
        space: Annotated[
            OptionalText, Field(description="Limit to one space (slug or id); empty for all.")
        ] = "",
        limit: Annotated[int, Field(ge=1, le=100, description="Page size (1-100).")] = 20,
        cursor: Annotated[
            OptionalText, Field(description="next_cursor from a previous call.")
        ] = "",
    ) -> RecentPagesResult:
        page = await reader.list_recent_pages(
            space=space or None, limit=limit, cursor=cursor or None
        )
        return RecentPagesResult(
            pages=[RecentPageItem.of(item) for item in page.items], next_cursor=page.next_cursor
        )

    async def list_comments(
        page_id: Annotated[str, Field(description="Page id or slug id.")],
        limit: Annotated[int, Field(ge=1, le=100, description="Page size (1-100).")] = 20,
        cursor: Annotated[
            OptionalText, Field(description="next_cursor from a previous call.")
        ] = "",
    ) -> CommentsResult:
        page = await reader.list_comments(page_id, limit=limit, cursor=cursor or None)
        return CommentsResult(
            comments=[CommentItem.of(comment) for comment in page.items],
            next_cursor=page.next_cursor,
        )

    server.add_tool(
        _guarded(gate, search),
        name="search",
        title="Search pages",
        description=(
            "Full-text search over wiki pages. Use it first to find pages about a topic. "
            "Returns hits with page_id, title, space, updated_at and a snippet where "
            "**bold** marks the matched words; the snippet is raw page text. Results are "
            "ranked by relevance; when next_offset is not null, call again with that "
            "offset for more. Then call get_page to read a hit. "
            + _ERRORS
            + "SPACE_NOT_ALLOWED, NOT_FOUND, INVALID_INPUT, AUTH_FAILED, RATE_LIMITED, "
            "UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_READ,
        structured_output=True,
    )
    server.add_tool(
        _guarded(gate, list_spaces),
        name="list_spaces",
        title="List spaces",
        description=(
            "List the wiki spaces this server can access, with id, slug, name, "
            "description and the account's role (admin, writer or reader; only admin and "
            "writer can edit). Use it to discover where content lives before browsing "
            "with list_children. Page with next_cursor. "
            + _ERRORS
            + "INVALID_INPUT, AUTH_FAILED, RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_READ,
        structured_output=True,
    )
    server.add_tool(
        _guarded(gate, get_page),
        name="get_page",
        title="Read a page",
        description=(
            "Read one page with its content. Returns id, title, space, parent_page_id, "
            "updated_at, is_locked, can_edit, format and content. Keep updated_at: "
            "update_page requires it. Formats: markdown is compact and best for reading "
            "but drops comments, mentions, colors, diagrams and embeds and turns tabs into "
            "headings; html keeps nearly "
            "everything (read html before replacing a rich page); json is the exact "
            "editor document and is large. content is null for an empty page. "
            + _ERRORS
            + "NOT_FOUND (missing or in trash), FORBIDDEN, SPACE_NOT_ALLOWED, "
            "INVALID_INPUT, AUTH_FAILED, RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_READ,
        structured_output=True,
    )
    server.add_tool(
        _guarded(gate, list_children),
        name="list_children",
        title="List child pages",
        description=(
            "Browse the page tree. Give space to list its top-level pages, or "
            "parent_page_id to list a page's children (exactly one is needed). Returns id, "
            "slug_id, title and has_children for each page, in tree order; recurse on pages "
            "with has_children. Page with next_cursor. "
            + _ERRORS
            + "INVALID_INPUT, FORBIDDEN, NOT_FOUND, SPACE_NOT_ALLOWED, AUTH_FAILED, "
            "RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_READ,
        structured_output=True,
    )

    server.add_tool(
        _guarded(gate, get_page_outline),
        name="get_page_outline",
        title="Read a page outline",
        description=(
            "List a page's top-level headings in order, with each heading's id, level and "
            "text, plus the page's updated_at. Use it before edit_section to find the "
            "section to change (headings nested inside other blocks are not listed). "
            + _ERRORS
            + "NOT_FOUND (missing or in trash), FORBIDDEN, SPACE_NOT_ALLOWED, INVALID_INPUT, "
            "AUTH_FAILED, RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_READ,
        structured_output=True,
    )
    server.add_tool(
        _guarded(gate, list_recent_pages),
        name="list_recent_pages",
        title="List recently updated pages",
        description=(
            "List pages by most recent update, across the accessible spaces or in one space. "
            "Use it to answer 'what changed lately?' or to find a page someone just edited. "
            "Returns id, title, space, parent_page_id and updated_at (no content). Page "
            "with next_cursor; a page can come back short or empty when recent changes are "
            "in spaces this server cannot access, so keep paging while next_cursor is set. "
            + _ERRORS
            + "SPACE_NOT_ALLOWED, FORBIDDEN, NOT_FOUND, INVALID_INPUT, AUTH_FAILED, "
            "RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_READ,
        structured_output=True,
    )
    server.add_tool(
        _guarded(gate, list_comments),
        name="list_comments",
        title="Read page comments",
        description=(
            "Read a page's comments, oldest first, as plain text (mentions appear as "
            "@name). Each comment has its author, created_at, whether it is resolved, its "
            "type (page or inline) and, for inline comments, the page text it refers to "
            "(selection). Replies have parent_comment_id. Use it before editing a page to see "
            "open discussions. Page with next_cursor. "
            + _ERRORS
            + "NOT_FOUND (missing or in trash), FORBIDDEN, SPACE_NOT_ALLOWED, INVALID_INPUT, "
            "AUTH_FAILED, RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_READ,
        structured_output=True,
    )


class ReplaceConfirmation(BaseModel):
    # Defaults to False: an accepted answer without a value counts as "not confirmed".
    confirm: bool = Field(default=False, description="Replace the whole page content")


class ReplaceCheck(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    status: Literal["not_needed", "unavailable", "ask", "refused"]
    # What a markdown replace would lose (markdown_losses); empty for other replaces.
    losses: list[str] = Field(default_factory=list[str])
    error: DocmostError | None = None


class ConfirmationGate(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    status: Literal["not_needed", "unavailable", "refused", "accepted", "declined"]
    losses: list[str] = Field(default_factory=list[str])
    error: DocmostError | None = None


_ELICITATION = ClientCapabilities(elicitation=ElicitationCapability())
_NOT_NEEDED = ConfirmationGate(status="not_needed")


def _confirmation_resolvers(
    reader: WikiReader, confirm_replace: bool
) -> Callable[..., ConfirmationGate]:
    """Resolver chain asking the user before a replace (elicitation).

    ``check`` decides whether to ask. For a markdown replace it first reads the page as
    json, because markdown cannot keep some content (tabs, mentions, diagrams...): the
    question then lists what would be lost, and when no question can be asked the replace
    is refused. If that read fails, or shows the page changed since the agent read it
    (``expected_updated_at``), the replace reports its typed error and writes nothing, so
    the losses the user is asked about are those of the version the agent read.
    ``ask`` only produces a question when one is needed and the host can show it;
    ``decide`` turns every outcome (accept, decline, cancel, not asked) into a gate status,
    so the tool always reports a typed result instead of an aborted call.
    """

    async def check(
        page_id: str,
        operation: str | None,
        content: str,
        format: Format,
        expected_updated_at: datetime,
        ctx: Context,
    ) -> ReplaceCheck:
        # Without content there is nothing to replace: the client rejects the call anyway.
        if operation != "replace" or not content:
            return ReplaceCheck(status="not_needed")
        losses: list[str] = []
        if format == "markdown":
            try:
                page = await reader.get_page(page_id, format="json")
            except DocmostError as exc:
                return ReplaceCheck(status="refused", error=exc)
            if page.updated_at != expected_updated_at:
                return ReplaceCheck(
                    status="refused", error=_stale(page.updated_at, expected_updated_at)
                )
            losses = markdown_losses(page.content)
        can_ask = ctx.session.check_client_capability(_ELICITATION)
        if losses and not (confirm_replace and can_ask):
            return ReplaceCheck(status="refused", error=_lossy_replace(losses))
        if not confirm_replace:
            return ReplaceCheck(status="not_needed")
        return ReplaceCheck(status="ask" if can_ask else "unavailable", losses=losses)

    def ask(
        page_id: str, state: Annotated[ReplaceCheck, Resolve(check)]
    ) -> Elicit[ReplaceConfirmation] | AcceptedElicitation[ReplaceConfirmation]:
        if state.status != "ask":
            # Placeholder only: no question was asked. `decide` ignores this value unless
            # the status is "ask", so it never counts as a user confirmation.
            return AcceptedElicitation(data=ReplaceConfirmation(confirm=True))
        if state.losses:
            return Elicit(
                f"Replace the entire content of Docmost page {_quoted(page_id)} with "
                "markdown? Everything currently on the page is deleted, including recent "
                f"edits by other people, and markdown cannot keep its {', '.join(state.losses)}"
                ": they would be lost. To keep them, decline and ask for the page to be "
                "read as html and replaced with html.",
                ReplaceConfirmation,
            )
        return Elicit(
            f"Replace the entire content of Docmost page {_quoted(page_id)}? Everything "
            "currently on "
            "the page is deleted, including recent edits by other people.",
            ReplaceConfirmation,
        )

    def decide(
        state: Annotated[ReplaceCheck, Resolve(check)],
        answer: Annotated[ElicitationResult[ReplaceConfirmation], Resolve(ask)],
    ) -> ConfirmationGate:
        if state.status != "ask":
            return ConfirmationGate(status=state.status, error=state.error)
        confirmed = isinstance(answer, AcceptedElicitation) and answer.data.confirm
        return ConfirmationGate(status="accepted" if confirmed else "declined", losses=state.losses)

    return decide


def _stale(current: datetime, expected: datetime) -> StalePageError:
    # Same wording as docmost-client's update_page, which checks it again at write time.
    return StalePageError(
        "The page changed since it was read: it was updated at "
        f"{current.isoformat()}, not {expected.isoformat()}. "
        "Read it again and reapply the change.",
        current_updated_at=current,
    )


def _lossy_replace(losses: Sequence[str]) -> LossyReplaceError:
    return LossyReplaceError(
        f"The page has content that markdown cannot keep ({', '.join(losses)}); a markdown "
        "replace would lose it, so nothing was changed. Read the page with get_page as "
        "html and replace it with the edited html instead."
    )


def _quoted(value: str, limit: int = 60) -> str:
    """Show agent-supplied text safely inside a question to the user: one line, bounded."""
    flat = " ".join("".join(ch if ch.isprintable() else " " for ch in value).split())
    return f'"{flat if len(flat) <= limit else flat[: limit - 1] + "…"}"'


def _register_audit_tool(server: MCPServer[Any], audit: AuditLog, gate: ToolGuard) -> None:
    async def audit_summary(
        since_hours: Annotated[
            int, Field(ge=1, le=8760, description="How far back to look, in hours (1-8760).")
        ] = 24,
    ) -> AuditSummaryResult:
        since = datetime.now(UTC) - timedelta(hours=since_hours)

        def read() -> AuditSummaryResult:
            return AuditSummaryResult.model_validate(
                dataclasses.asdict(summarize(read_events(audit.path, since)))
            )

        try:
            return await anyio.to_thread.run_sync(read)
        except OSError:
            raise AuditUnavailableError("The audit log cannot be read right now.") from None

    server.add_tool(
        _guarded(gate, audit_summary),
        name="audit_summary",
        title="Summarize this server's audit log",
        description=(
            "Summarize what this server recorded in its audit log over the last since_hours: "
            "calls per tool with ok/error counts, errors and refusals by code (for example "
            "CONFIRMATION_DECLINED or PAGE_BUSY), spaces, pages written or refused, and calls "
            "that never finished. It holds ids and outcomes only, never page content; read "
            "pages with get_page to describe them. " + _ERRORS + "AUDIT_UNAVAILABLE, INVALID_INPUT."
        ),
        annotations=_READ,
        structured_output=True,
    )


def _register_move_tool(server: MCPServer[Any], mover: WikiMover, gate: ToolGuard) -> None:
    async def move_page(
        page_id: Annotated[str, Field(description="Page id or slug id of the page to move.")],
        parent_page_id: Annotated[
            str,
            Field(
                description="New parent page (id or slug id); an empty string moves it to "
                "the space root."
            ),
        ],
        expected_updated_at: Annotated[
            AwareDatetime, Field(description="updated_at from your last get_page.")
        ],
        after_page_id: Annotated[
            OptionalText,
            Field(
                description="Place it right after this page under the new parent (see "
                "list_children). Omit to use placement."
            ),
        ] = "",
        placement: Annotated[
            Literal["start", "end"],
            Field(description="Without after_page_id: first or last under the new parent."),
        ] = "end",
    ) -> PageInfo:
        page = await mover.move_page(
            page_id,
            parent_page_id=parent_page_id or None,
            after_page_id=after_page_id or None,
            placement=placement,
            expected_updated_at=expected_updated_at,
        )
        return PageInfo.of(page)

    server.add_tool(
        _guarded(gate, move_page),
        name="move_page",
        title="Move a page",
        description=(
            "Move a page under another parent page, or to the root of its space, and place "
            "it among its new siblings: right after after_page_id, or first or last "
            "(placement). Docmost moves pages only within their space. Pass the "
            "updated_at from your last get_page as expected_updated_at. The content does "
            "not change. Returns the page after the move. "
            + _ERRORS
            + "STALE_PAGE (retryable after re-reading), MOVE_DISABLED, READ_ONLY, "
            "FORBIDDEN (locked or not editable), NOT_FOUND, SPACE_NOT_ALLOWED, "
            "INVALID_INPUT (e.g. another space, under its own descendant, no room between "
            "the neighbours), AUTH_FAILED, RATE_LIMITED, UPSTREAM_ERROR, "
            "UNSUPPORTED_VERSION."
        ),
        annotations=_MOVE,
        structured_output=True,
    )


def _register_comment_tool(
    server: MCPServer[Any], commenter: WikiCommenter, gate: ToolGuard
) -> None:
    async def add_comment(
        page_id: Annotated[str, Field(description="Page id or slug id.")],
        text: Annotated[str, Field(min_length=1, description="Comment text (plain text).")],
        parent_comment_id: Annotated[
            OptionalText, Field(description="Reply to this top-level comment id.")
        ] = "",
    ) -> CommentItem:
        comment = await commenter.create_comment(
            page_id, text, parent_comment_id=parent_comment_id or None
        )
        return CommentItem.of(comment)

    server.add_tool(
        _guarded(gate, add_comment),
        name="add_comment",
        title="Comment on a page",
        description=(
            "Add a page comment, or a reply to an existing top-level comment, in plain text "
            "(new lines become paragraphs; formatting and mentions are not supported). Use "
            "it to propose a change or ask a question instead of editing the page. The page "
            "watchers are notified. Returns the stored comment. "
            + _ERRORS
            + "COMMENTS_DISABLED, FORBIDDEN (the account needs edit access to the page), "
            "NOT_FOUND, SPACE_NOT_ALLOWED, INVALID_INPUT, "
            "AUTH_FAILED, RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_COMMENT,
        structured_output=True,
    )


class SectionCheck(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    status: Literal["ask", "not_needed", "unavailable", "busy", "precheck_failed"]
    retry_after: int | None = None
    error: DocmostError | None = None


class SectionGate(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    status: Literal["not_needed", "unavailable", "busy", "precheck_failed", "accepted", "declined"]
    retry_after: int | None = None
    error: DocmostError | None = None


_SECTION_NOT_NEEDED = SectionGate(status="not_needed")


def _section_resolvers(reader: WikiReader, confirm_replace: bool) -> Callable[..., SectionGate]:
    """Resolver chain for edit_section: refuse busy pages first, then ask the user.

    ``check`` reads the outline (cheap) so a page saved too recently is refused
    before any question. If that read fails, the edit reports its typed error and writes
    nothing: a transient failure must not skip the question.
    """

    async def check(page_id: str, ctx: Context) -> SectionCheck:
        try:
            outline = await reader.get_page_outline(page_id)
            wait = reader.busy_retry_after(outline.updated_at)
        except DocmostError as exc:
            return SectionCheck(status="precheck_failed", error=exc)
        if wait is not None:
            return SectionCheck(status="busy", retry_after=wait)
        if not confirm_replace:
            return SectionCheck(status="not_needed")
        if not ctx.session.check_client_capability(_ELICITATION):
            return SectionCheck(status="unavailable")
        return SectionCheck(status="ask")

    def ask(
        page_id: str, heading_id: str, state: Annotated[SectionCheck, Resolve(check)]
    ) -> Elicit[ReplaceConfirmation] | AcceptedElicitation[ReplaceConfirmation]:
        if state.status != "ask":
            # Placeholder only: no question was asked; `decide` ignores it.
            return AcceptedElicitation(data=ReplaceConfirmation(confirm=True))
        return Elicit(
            f"Rewrite the section {_quoted(heading_id)} of Docmost page {_quoted(page_id)}? "
            "Docmost rewrites the whole page to do it, so unsaved edits someone is making "
            "elsewhere on the page could be lost.",
            ReplaceConfirmation,
        )

    def decide(
        state: Annotated[SectionCheck, Resolve(check)],
        answer: Annotated[ElicitationResult[ReplaceConfirmation], Resolve(ask)],
    ) -> SectionGate:
        if state.status != "ask":
            return SectionGate(
                status=state.status, retry_after=state.retry_after, error=state.error
            )
        confirmed = isinstance(answer, AcceptedElicitation) and answer.data.confirm
        return SectionGate(status="accepted" if confirmed else "declined")

    return decide


def _register_write_tools(
    server: MCPServer[Any],
    writer: WikiWriter,
    reader: WikiReader,
    gate: ToolGuard,
    confirm_replace: bool,
) -> None:
    decide = _confirmation_resolvers(reader, confirm_replace)
    decide_section = _section_resolvers(reader, confirm_replace)

    async def edit_section(
        page_id: Annotated[str, Field(description="Page id or slug id.")],
        heading_id: Annotated[
            str, Field(description="Heading id from get_page_outline that starts the section.")
        ],
        operation: Annotated[
            Literal["replace", "prepend", "append"],
            Field(description="replace the section body, prepend after the heading, or append."),
        ],
        content: Annotated[str, Field(min_length=1, description="New content as HTML.")],
        expected_updated_at: Annotated[
            AwareDatetime,
            Field(description="updated_at from your last get_page_outline or get_page."),
        ],
        # Filled by the resolver chain, never by the caller.
        section_gate: Annotated[SectionGate, Resolve(decide_section)] = _SECTION_NOT_NEEDED,
    ) -> PageContent:
        if section_gate.error is not None:
            raise section_gate.error
        if section_gate.status == "busy" and section_gate.retry_after is not None:
            raise PageBusyError.after(section_gate.retry_after)
        if section_gate.status == "unavailable":
            raise ConfirmationUnavailableError(
                "A section edit needs the user's confirmation, but this MCP host cannot ask "
                "for it. Have the operator set DOCMOST_CONFIRM_REPLACE=0 to allow it."
            )
        if section_gate.status == "declined":
            raise ConfirmationDeclinedError(
                "The user did not confirm the section edit; nothing was changed."
            )
        page = await writer.edit_section(
            page_id,
            heading_id=heading_id,
            operation=operation,
            content=content,
            expected_updated_at=expected_updated_at,
        )
        return PageContent.of(page)

    async def create_page(
        space: Annotated[str, Field(description="Space slug or id to create the page in.")],
        title: Annotated[str, Field(min_length=1, description="Page title.")],
        content: Annotated[
            OptionalText,
            Field(description="Initial content in `format`; for json, a JSON-encoded document."),
        ] = "",
        format: Annotated[Format, Field(description="Format of content.")] = "markdown",
        parent_page_id: Annotated[
            OptionalText, Field(description="Create under this page (id or slug id).")
        ] = "",
    ) -> PageInfo:
        page = await writer.create_page(
            space=space,
            title=title,
            content=_decode(content, format),
            format=format,
            parent_page_id=parent_page_id or None,
            icon=None,
        )
        return PageInfo.of(page)

    async def update_page(
        page_id: Annotated[str, Field(description="Page id or slug id.")],
        expected_updated_at: Annotated[
            AwareDatetime,
            Field(
                description="updated_at from your last get_page; the update fails if it changed."
            ),
        ],
        content: Annotated[
            OptionalText,
            Field(description="Content in `format`; for json, a JSON-encoded document."),
        ] = "",
        operation: Annotated[
            Operation | None,
            Field(description="Required with content: append, prepend, or replace."),
        ] = None,
        format: Annotated[Format, Field(description="Format of content.")] = "markdown",
        title: Annotated[
            OptionalText, Field(description="New title; empty keeps the current one.")
        ] = "",
        # Filled by the resolver chain, never by the caller; the default only satisfies
        # Python's ordering of parameters with defaults.
        confirmation: Annotated[ConfirmationGate, Resolve(decide)] = _NOT_NEEDED,
    ) -> PageContent:
        if confirmation.error is not None:
            raise confirmation.error
        if confirmation.status == "unavailable":
            raise ConfirmationUnavailableError(
                "A replace needs the user's confirmation, but this MCP host cannot ask for "
                "it. Use append or prepend, or have the operator set "
                "DOCMOST_CONFIRM_REPLACE=0."
            )
        if confirmation.status == "declined":
            hint = (
                f" Markdown would have lost the page's {', '.join(confirmation.losses)}: to "
                "keep them, read the page as html and replace it with html."
                if confirmation.losses
                else ""
            )
            raise ConfirmationDeclinedError(
                "The user did not confirm the replace; nothing was changed." + hint
            )
        page = await writer.update_page(
            page_id,
            content=_decode(content, format),
            operation=operation,
            format=format,
            title=title or None,
            icon=None,
            expected_updated_at=expected_updated_at,
        )
        return PageContent.of(page)

    server.add_tool(
        _guarded(gate, create_page),
        name="create_page",
        title="Create a page",
        description=(
            "Create a new page in a space, optionally under a parent page, with optional "
            "initial content. Write markdown for prose (each single newline becomes a line "
            "break, so do not hard-wrap paragraphs), html for tables or rich layout, or json "
            "for an exact editor document. Mentions are rejected. Returns the new page's "
            "id, title, space and updated_at (not its content). "
            + _ERRORS
            + "READ_ONLY, SPACE_NOT_ALLOWED, FORBIDDEN, NOT_FOUND (parent), INVALID_INPUT, "
            "AUTH_FAILED, RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_CREATE,
        structured_output=True,
    )
    server.add_tool(
        _guarded(gate, edit_section),
        name="edit_section",
        title="Edit one section of a page",
        description=(
            "Change one section of a page instead of rewriting it: call get_page_outline, "
            "pick the heading whose section you want to change, and pass its id with the "
            "outline's updated_at. operation: replace swaps the section body (subsections "
            "included, the heading stays), prepend inserts right after the heading, append "
            "inserts at the end of the section. content is HTML (e.g. <p>, <ul>, <table>); "
            "it must be well-formed and may keep mentions already on the page but not add "
            "new ones (they notify people). Docmost can only save whole "
            "pages, so if the page was saved very recently (DOCMOST_BUSY_WINDOW_SECONDS, "
            f"{DEFAULT_BUSY_WINDOW_SECONDS} by default) the call fails with "
            "PAGE_BUSY (wait retry_after_seconds and retry), and otherwise the user may be "
            "asked to confirm. Returns the page as stored (html). "
            + _ERRORS
            + "PAGE_BUSY (retryable), STALE_PAGE (retryable after re-reading), CLOCK_SKEW "
            "(Docmost's and the local clock disagree; an operator must fix them), "
            "CONFIRMATION_DECLINED, CONFIRMATION_UNAVAILABLE, NOT_FOUND (page or heading), "
            "READ_ONLY, FORBIDDEN, SPACE_NOT_ALLOWED, INVALID_INPUT, AUTH_FAILED, "
            "RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_UPDATE,
        structured_output=True,
    )
    server.add_tool(
        _guarded(gate, update_page),
        name="update_page",
        title="Update a page",
        description=(
            "Change a page's content and/or title. Call get_page first and pass its "
            "updated_at as expected_updated_at; if someone changed the page since, the call "
            "fails with STALE_PAGE and nothing is written: read it again and redo the "
            "change. operation: append or prepend add content at the end or start and are "
            "safe with people editing; replace deletes the whole body first, including "
            "recent edits, so use it only when asked to rewrite. To replace a page with "
            "rich content, read it as html and send edited html; markdown would drop "
            "comments, mentions, colors and diagrams. Content may keep mentions already on "
            "the page but not add new ones (they notify people). A replace may ask the user "
            "to confirm first. A markdown replace of a page with content markdown cannot "
            "keep (tabs, mentions, diagrams, comment anchors, colors...) is refused with "
            "LOSSY_REPLACE unless the user is asked and accepts the loss. Returns the page "
            "as stored. "
            + _ERRORS
            + "STALE_PAGE (retryable after re-reading), CONFIRMATION_DECLINED, "
            "CONFIRMATION_UNAVAILABLE, LOSSY_REPLACE (read as html, replace with html), "
            "READ_ONLY, FORBIDDEN (locked or not "
            "editable), NOT_FOUND, SPACE_NOT_ALLOWED, INVALID_INPUT, AUTH_FAILED, "
            "RATE_LIMITED, UPSTREAM_ERROR, UNSUPPORTED_VERSION."
        ),
        annotations=_UPDATE,
        structured_output=True,
    )


# Every optional string parameter in this module is typed plain `str`, with "" meaning
# "not given": the SDK JSON-decodes string arguments of any other annotation, which would
# turn Markdown such as "[1, 2]" into a list or a space slug such as "null" into None.
def _decode(content: str, format: Format) -> str | dict[str, Any] | None:
    if not content:
        return None
    if format != "json":
        return content
    try:
        document = json.loads(content)
    except ValueError:
        raise InvalidRequestError("content is not valid JSON.") from None
    if not isinstance(document, dict):
        raise InvalidRequestError("content must be a JSON object when format is json.")
    return cast(dict[str, Any], document)
