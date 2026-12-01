"""What a markdown write would lose from a page's ProseMirror JSON (pure, no I/O)."""

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from yugen_docmost_mcp.markdown_loss import markdown_losses

# Real page JSON recorded from each supported Docmost by docmost-client's fixtures.
FIXTURES = Path(__file__).resolve().parents[2] / "docmost-client" / "tests" / "fixtures"


def recorded(version: str) -> dict[str, Any]:
    """The page content Docmost returned for ``format: json`` (heading, paragraph, list)."""
    page = json.loads((FIXTURES / version / "recorded" / "page_info_json.json").read_text())
    return page["content"]


def text(value: str, *marks: dict[str, Any]) -> dict[str, Any]:
    node: dict[str, Any] = {"type": "text", "text": value}
    return node | {"marks": list(marks)} if marks else node


def paragraph(*inline: dict[str, Any]) -> dict[str, Any]:
    attrs = {"dir": "auto", "id": "pqwertyuiopa", "indent": 0, "textAlign": None}
    return {"type": "paragraph", "attrs": attrs, "content": list(inline)}


def with_blocks(*blocks: dict[str, Any]) -> dict[str, Any]:
    """The recorded page with ``blocks`` appended at the top level."""
    document = copy.deepcopy(recorded("v0_97_0"))
    document["content"].extend(blocks)
    return document


MENTION = {
    "type": "mention",
    "attrs": {
        "id": "m1",
        "label": "Ana",
        "entityType": "user",
        "entityId": "0192b7a4-0000-7000-8000-00000000a001",
        "creatorId": "0192b7a4-0000-7000-8000-00000000a002",
    },
}


def tab(tab_id: str, label: str, *blocks: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": "tab",
        "attrs": {"id": tab_id},
        "content": [
            {"type": "tabLabel", "content": [text(label)]},
            {"type": "tabPanel", "content": list(blocks)},
        ],
    }


TABS = {
    "type": "tabs",
    "content": [
        tab("tab-windows", "Windows", paragraph(text("Run setup.exe"))),
        tab("tab-linux", "Linux", paragraph(text("Run setup.sh"))),
    ],
}
DIAGRAM_ATTRS = {"src": "/api/files/f1/diagram.svg", "title": "Flow", "attachmentId": "f1"}


@pytest.mark.parametrize("version", ["v0_96_0", "v0_97_0"])
def test_recorded_pages_with_plain_content_lose_nothing(version: str) -> None:
    assert markdown_losses(recorded(version)) == []


@pytest.mark.parametrize("document", [None, {}, {"type": "doc"}, {"type": "doc", "content": []}])
def test_empty_pages_lose_nothing(document: object) -> None:
    assert markdown_losses(document) == []


@pytest.mark.parametrize(
    ("block", "lost"),
    [
        (TABS, "tabs"),
        (
            {
                "type": "columns",
                "attrs": {"layout": "two_equal"},
                "content": [
                    {"type": "column", "content": [paragraph(text("Left"))]},
                    {"type": "column", "content": [paragraph(text("Right"))]},
                ],
            },
            "columns",
        ),
        ({"type": "subpages"}, "subpages blocks"),
        ({"type": "transclusionSource", "content": [paragraph(text("Shared"))]}, "transclusions"),
        ({"type": "transclusionReference", "attrs": {"sourceId": "s1"}}, "transclusions"),
        ({"type": "base", "attrs": {"baseId": "b1"}}, "base embeds"),
        ({"type": "drawio", "attrs": DIAGRAM_ATTRS}, "diagrams"),
        ({"type": "excalidraw", "attrs": DIAGRAM_ATTRS}, "diagrams"),
        ({"type": "attachment", "attrs": {"url": "/api/files/f2/a.pdf"}}, "attachments"),
        (
            {"type": "embed", "attrs": {"src": "https://example.com", "provider": "iframe"}},
            "embeds",
        ),
        ({"type": "youtube", "attrs": {"src": "https://www.youtube.com/watch?v=x"}}, "embeds"),
        ({"type": "video", "attrs": {"src": "/api/files/f3/demo.mp4"}}, "videos"),
        (
            {"type": "integrationCard", "attrs": {"url": "https://example.com/i/1"}},
            "integration cards",
        ),
        ({"type": "pageBreak"}, "page breaks"),
        (paragraph(text("State "), {"type": "status", "attrs": {"text": "Done"}}), "status badges"),
        (paragraph(text("Ask "), MENTION), "mentions"),
        (
            paragraph({"type": "integrationMention", "attrs": {"url": "https://example.com/i/2"}}),
            "integration mentions",
        ),
    ],
)
def test_nodes_markdown_cannot_keep_are_reported(block: dict[str, Any], lost: str) -> None:
    assert markdown_losses(with_blocks(block)) == [lost]


@pytest.mark.parametrize(
    ("mark", "lost"),
    [
        (
            {"type": "comment", "attrs": {"commentId": "c1", "resolved": False}},
            "inline comment anchors",
        ),
        ({"type": "textStyle", "attrs": {"color": "#e03131"}}, "text colors"),
        ({"type": "highlight", "attrs": {"color": None, "colorName": None}}, "highlights"),
        ({"type": "underline"}, "underline"),
        ({"type": "subscript"}, "subscript"),
        ({"type": "superscript"}, "superscript"),
    ],
)
def test_marks_markdown_cannot_keep_are_reported(mark: dict[str, Any], lost: str) -> None:
    document = with_blocks(paragraph(text("Restart "), text("now", mark)))

    assert markdown_losses(document) == [lost]


def test_a_text_style_without_a_color_loses_nothing() -> None:
    # Docmost's textStyle mark only carries Color's attribute; without it nothing shows.
    mark = {"type": "textStyle", "attrs": {"color": None}}

    assert markdown_losses(with_blocks(paragraph(text("plain", mark)))) == []


def test_nested_content_is_found_and_each_loss_is_listed_once() -> None:
    nested = tab("tab-mac", "macOS", paragraph(text("Ask "), MENTION, text(" or "), MENTION))
    tabs = TABS | {"content": [*TABS["content"], nested]}
    diagrams = [{"type": "drawio", "attrs": DIAGRAM_ATTRS}, {"type": "excalidraw", "attrs": {}}]

    assert markdown_losses(with_blocks(tabs, *diagrams)) == ["tabs", "diagrams", "mentions"]


def test_the_order_does_not_depend_on_the_page() -> None:
    commented = text("note", {"type": "comment", "attrs": {"commentId": "c1"}})
    blocks = [paragraph(text("Ask "), MENTION, commented), TABS]

    assert markdown_losses(with_blocks(*blocks)) == markdown_losses(with_blocks(*blocks[::-1]))


def test_content_markdown_keeps_in_a_simpler_form_is_not_reported() -> None:
    # Rows the loss matrix marks as degraded (not lost) in a markdown write.
    cell = {"type": "tableCell", "attrs": {"colspan": 1, "rowspan": 1, "colwidth": None}}
    table = {
        "type": "table",
        "content": [
            {
                "type": "tableRow",
                "content": [
                    {"type": "tableHeader", "content": [paragraph(text("Service"))]},
                    cell | {"content": [paragraph(text("Owner"))]},
                ],
            }
        ],
    }
    blocks = [
        table,
        {"type": "image", "attrs": {"src": "/api/files/f4/shot.png", "width": "640"}},
        {"type": "callout", "attrs": {"type": "warning"}, "content": [paragraph(text("Careful"))]},
        {
            "type": "taskList",
            "content": [
                {"type": "taskItem", "attrs": {"checked": True}, "content": [paragraph(text("Do"))]}
            ],
        },
        paragraph(text("bold", {"type": "bold"}), text(" link", {"type": "link"})),
    ]

    assert markdown_losses(with_blocks(*blocks)) == []
