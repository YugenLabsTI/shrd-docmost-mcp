"""What a markdown write would lose from a page (pure, no I/O).

An agent that reads a page as markdown and writes it back with ``replace`` silently drops
everything markdown cannot express: tabs come back as plain headings, mentions as plain
text, diagrams as static images. ``markdown_losses`` lists those elements from the page's
ProseMirror JSON so a caller can warn before writing.
"""

from typing import Any, cast

# The loss matrix in docs/docmost-api-v0.96.0.md (section 5.4) and its additions in
# docs/docmost-api-v0.97.0.md (section 3): every node or mark type whose "Markdown write"
# column is ❌. Change these tables and the matrix together, for each supported Docmost
# version. Not listed: rows that markdown keeps in a simpler form (⚠️: tables, images,
# callouts, details, task lists), and attributes every block carries (block ids, text
# align, indent). Type names are Docmost's and Tiptap's extension names.
_LOST_NODES: dict[str, str] = {
    "tabs": "tabs",
    "columns": "columns",
    "subpages": "subpages blocks",
    "transclusionSource": "transclusions",
    "transclusionReference": "transclusions",
    "base": "base embeds",
    "drawio": "diagrams",
    "excalidraw": "diagrams",
    "attachment": "attachments",
    "embed": "embeds",
    "youtube": "embeds",
    "video": "videos",
    "integrationCard": "integration cards",
    "pageBreak": "page breaks",
    "status": "status badges",
    "mention": "mentions",
    "integrationMention": "integration mentions",
}
_LOST_MARKS: dict[str, str] = {
    "comment": "inline comment anchors",
    # Docmost's textStyle mark only carries Color's `color`; without one nothing shows.
    "textStyle": "text colors",
    "highlight": "highlights",
    "underline": "underline",
    "subscript": "subscript",
    "superscript": "superscript",
}
# Report order: the tables' order, so the result does not depend on the page.
_ORDER = tuple(dict.fromkeys([*_LOST_NODES.values(), *_LOST_MARKS.values()]))


def markdown_losses(document: object) -> list[str]:
    """What a markdown write of ``document`` would lose, in plain words; empty if nothing.

    ``document`` is a page's ProseMirror JSON (``get_page(..., format="json").content``).
    Each loss is listed once, in a fixed order (for example ``["tabs", "mentions"]``).
    """
    found: set[str] = set()
    pending: list[object] = [document]
    while pending:
        node = pending.pop()
        if not isinstance(node, dict):
            continue
        mapping = cast(dict[str, Any], node)
        kind = mapping.get("type")
        if isinstance(kind, str) and kind in _LOST_NODES:
            found.add(_LOST_NODES[kind])
        for mark in _items(mapping.get("marks")):
            label = _lost_mark(mark)
            if label is not None:
                found.add(label)
        pending.extend(_items(mapping.get("content")))
    return [label for label in _ORDER if label in found]


def _lost_mark(mark: object) -> str | None:
    if not isinstance(mark, dict):
        return None
    mapping = cast(dict[str, Any], mark)
    kind = mapping.get("type")
    if not isinstance(kind, str) or kind not in _LOST_MARKS:
        return None
    if kind == "textStyle":
        attrs = mapping.get("attrs")
        if not isinstance(attrs, dict) or not cast(dict[str, Any], attrs).get("color"):
            return None
    return _LOST_MARKS[kind]


def _items(value: object) -> list[object]:
    return cast(list[object], value) if isinstance(value, list) else []
