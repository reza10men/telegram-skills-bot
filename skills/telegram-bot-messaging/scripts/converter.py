#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Telegram Bot Messaging — Rich Messages & Widget Validator (Bot API 10.1–10.5)
-----------------------------------------------------------------------------
Pre-flight validation and InputRichMessage payload builder for Telegram Rich
Messages (HTML, Markdown, and Blocks modes) and Bot API 10.4 HTML Widgets.
Grounded in the official Telegram Bot API 10.5 specification.
"""

import re
import sys
import zlib
import json
from typing import Dict, Any, List, Optional

# Ensure UTF-8 output across Windows, Linux, and macOS consoles
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass

# Official Telegram Bot API 10.1–10.5 Hard Ceilings
MAX_CHARACTERS = 32768
# Unofficial skill heuristic (NOT a Telegram API limit): desktop/older clients
# can silently truncate large uncollapsed tables above ~8,000 chars.
CLIENT_SAFE_THRESHOLD = 8000
MAX_BLOCKS = 500
MAX_NESTING_DEPTH = 16
MAX_MEDIA_ATTACHMENTS = 50
MAX_TABLE_COLUMNS = 20
MAX_BUTTONS_PER_ROW = 8
# Unofficial skill readability guideline (NOT a Telegram API limit): the
# official Rich Message Limits list sets no per-message row cap.
MAX_BUTTON_ROWS_RECOMMENDED = 10
MAX_BUTTON_ROWS = MAX_BUTTON_ROWS_RECOMMENDED  # backward-compatible alias

# Map limits (official InputRichBlockMap)
MAX_MAP_ZOOM = 24
MAX_MAP_DIMENSION = 10000
MAX_MAP_DIMENSION_SUM = 10000
MAX_MAP_ASPECT_RATIO = 20

# Bot API 10.4 HTML Widgets (sendWidget) — official size limits
WIDGET_MIN_HTML_BYTES = 1
WIDGET_MAX_HTML_BYTES = 32768
WIDGET_MAX_COMPRESSED_BYTES = 4096
WIDGET_MAX_CHAT_DATA_BYTES = 1024
WIDGET_MAX_PUBLIC_DATA_BYTES = 1024
WIDGET_MAX_CAPTION_CHARS = 1024
WIDGET_MIN_WIDTH = 200
WIDGET_MIN_HEIGHT = 50
WIDGET_MAX_HEIGHT = 600

# Bot API 10.4–10.5: widgets are blocked for general bots in production since
# Nov 13, 2026 (400 INPUT_MEDIA_WIDGET_NOT_ALLOWED; not restored in 10.5).
WIDGET_BLOCKED_NOTE = (
    "HTML widgets are blocked for general bots in production since Nov 13, 2026 "
    "(400 INPUT_MEDIA_WIDGET_NOT_ALLOWED, Bot API 10.4; not restored in 10.5). "
    "This widget is valid for the test server / future re-enablement only — "
    "ship a Rich Message fallback in production."
)

# Supported HTML Tags in Telegram Rich Messages (Bot API 10.1–10.5)
VALID_HTML_TAGS = {
    'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
    'p', 'footer', 'hr', 'br',
    'table', 'caption', 'tr', 'th', 'td',
    'details', 'summary',
    'ul', 'ol', 'li',
    'input',
    'blockquote', 'aside', 'cite',
    'tg-button-row', 'tg-button',
    'tg-collage', 'tg-slideshow', 'figure', 'figcaption',
    'tg-map',
    'tg-math', 'tg-math-block', 'tg-time', 'tg-emoji', 'tg-thinking', 'tg-spoiler', 'tg-reference',
    'tg-document',
    'a', 'b', 'strong', 'i', 'em', 'u', 'ins', 's', 'strike', 'del', 'mark', 'code', 'pre', 'sub', 'sup',
    'img', 'video', 'audio',
}

VALID_BUTTON_TYPES = {
    'url', 'callback_data', 'copy_text', 'web_app', 'login_url',
    'switch_inline_query', 'switch_inline_query_current_chat',
    'switch_inline_query_chosen_chat', 'disabled',
}

VALID_BUTTON_STYLES = {'primary', 'success', 'danger', 'link'}

# Official InputRichBlock `type` strings (Bot API 10.1–10.5, all 24 types)
VALID_BLOCK_TYPES = {
    'paragraph',
    'heading',
    'pre',
    'footer',
    'divider',
    'mathematical_expression',
    'anchor',
    'list',
    'blockquote',
    'expandable_blockquote',
    'pullquote',
    'collage',
    'slideshow',
    'table',
    'details',
    'map',
    'buttons',
    'animation',
    'audio',
    'document',
    'photo',
    'video',
    'voice_note',
    'thinking',
}

# Common wrong/legacy block type aliases to flag with a helpful correction
WRONG_BLOCK_TYPE_MAP = {
    'section_heading': 'heading',
    'preformatted': 'pre',
    'block_quotation': 'blockquote',
    'expandable_block_quotation': 'expandable_blockquote',
    'pull_quotation': 'pullquote',
}

VALID_LIST_ITEM_LABEL_TYPES = {'a', 'A', 'i', 'I', '1'}
VALID_TABLE_ALIGN = {'left', 'center', 'right'}
VALID_TABLE_VALIGN = {'top', 'middle', 'bottom'}

# Strictly supported named HTML entities in Telegram Bot API
VALID_NAMED_ENTITIES = {
    'lt', 'gt', 'amp', 'quot', 'apos', 'nbsp',
    'hellip', 'mdash', 'ndash', 'lsquo', 'rsquo', 'ldquo', 'rdquo',
}

# Date-Time format regex per official Telegram specification: r|w?[dD]?[tT]?
TG_TIME_FORMAT_REGEX = re.compile(r'^(?:r|w?[dD]?[tT]?)$')


def is_persian_arabic(text: str) -> bool:
    """True if ANY RTL character (Hebrew, Arabic, Persian, Urdu) is present (threshold = 1)."""
    return bool(re.search(r'[\u0590-\u05FF\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF\uFB50-\uFDFF\uFE70-\uFEFF]', text or ""))


def validate_widget_data(data, name: str) -> List[str]:
    """Validate widget chat_data / public_data (Bot API 10.4): 0-1024 bytes each."""
    issues: List[str] = []
    if data is None:
        return issues
    if isinstance(data, (dict, list)):
        raw = json.dumps(data, ensure_ascii=False).encode("utf-8")
    elif isinstance(data, bytes):
        raw = data
    else:
        raw = str(data).encode("utf-8")
    if len(raw) > WIDGET_MAX_CHAT_DATA_BYTES:
        issues.append(f"Widget {name} is {len(raw)} bytes, over the {WIDGET_MAX_CHAT_DATA_BYTES}-byte limit.")
    return issues


def validate_widget_html(html: str, chat_data=None, public_data=None) -> Dict[str, Any]:
    """Validate an HTML widget (Bot API 10.4) for size and sandbox rules.

    Allows inline <script> (widgets are interactive HTML), while rejecting
    external <script src=...>, inline on* event-handler attributes, <iframe>,
    <link>, localStorage/sessionStorage, and network calls (fetch/WebSocket/XHR).
    Flags Telegram.WebApp usage (widgets use TelegramWidget, not Mini App API).
    A valid result does NOT mean Telegram will accept it from a general bot in
    production — see WIDGET_BLOCKED_NOTE.
    """
    raw = html.encode("utf-8")
    compressed = zlib.compress(raw, 9)
    issues: List[str] = []
    warnings: List[str] = [WIDGET_BLOCKED_NOTE]

    if len(raw) < WIDGET_MIN_HTML_BYTES:
        issues.append("Widget HTML must not be empty (minimum 1 byte).")
    if len(raw) > WIDGET_MAX_HTML_BYTES:
        issues.append(f"Widget HTML is {len(raw)} bytes, over the {WIDGET_MAX_HTML_BYTES}-byte limit.")
    if len(compressed) > WIDGET_MAX_COMPRESSED_BYTES:
        issues.append(
            f"Widget HTML is {len(compressed)} bytes after zlib-9 compression, "
            f"over the {WIDGET_MAX_COMPRESSED_BYTES}-byte limit."
        )
    if b"\x00" in raw:
        issues.append("Widget HTML must not contain NUL bytes (INPUT_MEDIA_WIDGET_HTML_INVALID).")
    if re.search(r"\bfetch\s*\(|WebSocket|XMLHttpRequest", html):
        issues.append("Widgets run sandboxed with no network access — fetch / WebSocket / XHR will fail.")
    if re.search(r"<script\b[^>]*\bsrc\s*=", html, re.IGNORECASE):
        issues.append("Widgets must not use <script src=...>: no network access. Inline the script instead.")
    if re.search(r"\son\w+\s*=", html, re.IGNORECASE):
        issues.append("Widgets must not use on* event-handler attributes (e.g. onclick).")
    if re.search(r"<iframe\b", html, re.IGNORECASE):
        issues.append("Widgets must not contain <iframe> tags.")
    if re.search(r"<link\b", html, re.IGNORECASE):
        issues.append("Widgets must not contain <link> tags.")
    if re.search(r"localStorage|sessionStorage", html):
        issues.append("Widgets must not use localStorage / sessionStorage.")
    if re.search(r"Telegram\.WebApp", html):
        warnings.append(
            "Telegram.WebApp is the Mini App API, not the widget API — widgets use TelegramWidget."
        )
    if re.search(r"https?://", html):
        warnings.append("Widgets have no network access; external URLs in the HTML will not load.")

    issues.extend(validate_widget_data(chat_data, "chat_data"))
    issues.extend(validate_widget_data(public_data, "public_data"))

    return {
        "valid": len(issues) == 0,
        "raw_bytes": len(raw),
        "compressed_bytes": len(compressed),
        "issues": issues,
        "warnings": warnings,
    }


def validate_rich_blocks(blocks, is_draft: bool = False) -> Dict[str, Any]:
    """Validate a blocks-mode payload (list of InputRichBlock, or dict with 'blocks').

    Enforces Bot API 10.1–10.5 official InputRichBlock `type` strings, 500-block
    and 16-nesting limits, 50-media limit, table column/cell alignment rules,
    Bot API 10.5 expandable_blockquote (`blocks`, not `text`), pullquote (`text`,
    not `blocks`), and thinking block restriction (drafts only).
    """
    issues: List[str] = []
    warnings: List[str] = []

    if isinstance(blocks, dict) and "blocks" in blocks:
        blocks = blocks["blocks"]
    if not isinstance(blocks, list):
        return {
            "valid": False,
            "issues": ["Blocks payload must be a JSON array of InputRichBlock objects."],
            "warnings": [],
            "block_count": 0,
            "max_depth": 0,
            "media_count": 0,
        }
    if len(blocks) == 0:
        return {
            "valid": False,
            "issues": ["Blocks payload must not be empty."],
            "warnings": [],
            "block_count": 0,
            "max_depth": 0,
            "media_count": 0,
        }

    block_count = [0]
    max_depth = [0]
    media_count = [0]
    media_block_types = {"animation", "audio", "document", "photo", "video", "voice_note"}

    def walk_block(node: Any, depth: int, path: str):
        max_depth[0] = max(max_depth[0], depth)
        if depth > MAX_NESTING_DEPTH:
            issues.append(f"{path}: nesting depth exceeds {MAX_NESTING_DEPTH} levels.")
            return
        if not isinstance(node, dict):
            issues.append(f"{path}: each block must be a JSON object.")
            return

        btype = node.get("type")
        if not isinstance(btype, str) or not btype:
            issues.append(f"{path}: block is missing required string field 'type'.")
            return

        block_count[0] += 1

        if btype in WRONG_BLOCK_TYPE_MAP:
            issues.append(
                f"{path}: invalid block type '{btype}'. Official Bot API type string is "
                f"'{WRONG_BLOCK_TYPE_MAP[btype]}'."
            )
            return
        if btype not in VALID_BLOCK_TYPES:
            issues.append(f"{path}: unknown InputRichBlock type '{btype}'.")
            return

        if btype in media_block_types:
            media_count[0] += 1

        if btype == "thinking" and not is_draft:
            issues.append(f"{path}: 'thinking' block is permitted ONLY in sendRichMessageDraft, not sendRichMessage.")

        if btype == "heading":
            size = node.get("size")
            if not isinstance(size, int) or not (1 <= size <= 6):
                issues.append(f"{path}: 'heading' requires integer 'size' between 1 and 6.")
            if "text" not in node:
                issues.append(f"{path}: 'heading' requires 'text'.")

        elif btype == "expandable_blockquote":
            if "text" in node:
                issues.append(
                    f"{path}: Bot API 10.5 replaced 'text' with 'blocks' in InputRichBlockExpandableBlockQuotation."
                )
            if not isinstance(node.get("blocks"), list) or len(node["blocks"]) == 0:
                issues.append(f"{path}: 'expandable_blockquote' requires non-empty array 'blocks'.")
            else:
                for i, child in enumerate(node["blocks"]):
                    walk_block(child, depth + 1, f"{path}.blocks[{i}]")

        elif btype == "blockquote":
            if not isinstance(node.get("blocks"), list) or len(node["blocks"]) == 0:
                issues.append(f"{path}: 'blockquote' requires non-empty array 'blocks'.")
            else:
                for i, child in enumerate(node["blocks"]):
                    walk_block(child, depth + 1, f"{path}.blocks[{i}]")

        elif btype == "pullquote":
            if "blocks" in node and "text" not in node:
                issues.append(f"{path}: 'pullquote' takes 'text' (RichText), not 'blocks'.")
            elif "text" not in node:
                issues.append(f"{path}: 'pullquote' requires 'text'.")

        elif btype == "details":
            if "summary" not in node:
                issues.append(f"{path}: 'details' requires 'summary'.")
            if not isinstance(node.get("blocks"), list):
                issues.append(f"{path}: 'details' requires array 'blocks'.")
            else:
                for i, child in enumerate(node["blocks"]):
                    walk_block(child, depth + 1, f"{path}.blocks[{i}]")

        elif btype in ("collage", "slideshow"):
            if not isinstance(node.get("blocks"), list) or len(node["blocks"]) == 0:
                issues.append(f"{path}: '{btype}' requires non-empty array 'blocks'.")
            else:
                for i, child in enumerate(node["blocks"]):
                    walk_block(child, depth + 1, f"{path}.blocks[{i}]")

        elif btype == "list":
            items = node.get("items")
            if not isinstance(items, list) or len(items) == 0:
                issues.append(f"{path}: 'list' requires non-empty array 'items'.")
            else:
                for i, item in enumerate(items):
                    ipath = f"{path}.items[{i}]"
                    block_count[0] += 1  # list items count toward 500-block ceiling
                    if not isinstance(item, dict):
                        issues.append(f"{ipath}: list item must be a JSON object.")
                        continue
                    if "type" in item:
                        if item["type"] == "list_item":
                            issues.append(
                                f"{ipath}: InputRichBlockListItem does not take type='list_item'. "
                                "Omit 'type' for unordered lists, or use 'a'|'A'|'i'|'I'|'1' for ordered lists."
                            )
                        elif item["type"] not in VALID_LIST_ITEM_LABEL_TYPES:
                            issues.append(
                                f"{ipath}: invalid ordered list label type '{item['type']}'. "
                                "Must be one of 'a', 'A', 'i', 'I', or '1'."
                            )
                    if not isinstance(item.get("blocks"), list) or len(item["blocks"]) == 0:
                        issues.append(f"{ipath}: list item requires non-empty array 'blocks'.")
                    else:
                        for j, child in enumerate(item["blocks"]):
                            walk_block(child, depth + 1, f"{ipath}.blocks[{j}]")

        elif btype == "table":
            rows = node.get("cells")
            if not isinstance(rows, list) or len(rows) == 0:
                issues.append(f"{path}: 'table' requires non-empty 2D array 'cells'.")
            else:
                for r_idx, row in enumerate(rows):
                    block_count[0] += 1  # table rows count toward 500-block ceiling
                    if not isinstance(row, list):
                        issues.append(f"{path}.cells[{r_idx}]: table row must be an array of RichBlockTableCell.")
                        continue
                    total_cols = 0
                    for c_idx, cell in enumerate(row):
                        cpath = f"{path}.cells[{r_idx}][{c_idx}]"
                        if not isinstance(cell, dict):
                            issues.append(f"{cpath}: cell must be a JSON object.")
                            continue
                        colspan = cell.get("colspan", 1)
                        total_cols += colspan if isinstance(colspan, int) and colspan > 0 else 1
                        if cell.get("align") not in VALID_TABLE_ALIGN:
                            issues.append(
                                f"{cpath}: RichBlockTableCell requires 'align' ('left', 'center', or 'right')."
                            )
                        if cell.get("valign") not in VALID_TABLE_VALIGN:
                            issues.append(
                                f"{cpath}: RichBlockTableCell requires 'valign' ('top', 'middle', or 'bottom')."
                            )
                    if total_cols > MAX_TABLE_COLUMNS:
                        issues.append(
                            f"{path}.cells[{r_idx}]: row has {total_cols} columns (max {MAX_TABLE_COLUMNS})."
                        )

        elif btype == "buttons":
            btns = node.get("buttons")
            if not isinstance(btns, list) or not (1 <= len(btns) <= MAX_BUTTONS_PER_ROW):
                issues.append(f"{path}: 'buttons' requires 1–{MAX_BUTTONS_PER_ROW} RichMessageButton items.")
            else:
                for b_idx, btn in enumerate(btns):
                    bpath = f"{path}.buttons[{b_idx}]"
                    if not isinstance(btn, dict):
                        issues.append(f"{bpath}: button must be a JSON object.")
                        continue
                    if btn.get("style") == "link" and "callback_data" not in btn:
                        issues.append(f"{bpath}: style='link' is permitted ONLY for callback_data buttons.")
                    if "callback_data" in btn and len(str(btn["callback_data"]).encode("utf-8")) > 64:
                        issues.append(f"{bpath}: callback_data exceeds 64 bytes.")
            if "align" in node and node["align"] not in VALID_TABLE_ALIGN:
                issues.append(f"{path}: invalid buttons align '{node['align']}' (allowed: left, center, right).")

        elif btype == "map":
            if "location" not in node or not isinstance(node["location"], dict):
                issues.append(f"{path}: 'map' requires 'location' object with latitude and longitude.")
            zoom = node.get("zoom")
            if zoom is not None and (not isinstance(zoom, int) or not (0 <= zoom <= MAX_MAP_ZOOM)):
                issues.append(f"{path}: map zoom must be an integer 0–{MAX_MAP_ZOOM}.")
            w, h = node.get("width"), node.get("height")
            if w is not None and (not isinstance(w, int) or not (0 <= w <= MAX_MAP_DIMENSION)):
                issues.append(f"{path}: map width must be 0–{MAX_MAP_DIMENSION}.")
            if h is not None and (not isinstance(h, int) or not (0 <= h <= MAX_MAP_DIMENSION)):
                issues.append(f"{path}: map height must be 0–{MAX_MAP_DIMENSION}.")
            if isinstance(w, int) and isinstance(h, int):
                if w + h > MAX_MAP_DIMENSION_SUM:
                    issues.append(f"{path}: map width + height ({w + h}) exceeds {MAX_MAP_DIMENSION_SUM}.")
                if w > 0 and h > 0 and (w / h > MAX_MAP_ASPECT_RATIO or h / w > MAX_MAP_ASPECT_RATIO):
                    issues.append(f"{path}: map aspect ratio exceeds {MAX_MAP_ASPECT_RATIO}.")

    for i, blk in enumerate(blocks):
        walk_block(blk, 1, f"blocks[{i}]")

    if block_count[0] > MAX_BLOCKS:
        issues.append(f"Block count ({block_count[0]}) exceeds Telegram maximum ({MAX_BLOCKS} blocks).")
    if media_count[0] > MAX_MEDIA_ATTACHMENTS:
        issues.append(f"Media attachments ({media_count[0]}) exceed Telegram maximum ({MAX_MEDIA_ATTACHMENTS}).")

    return {
        "valid": len(issues) == 0,
        "issues": issues,
        "warnings": warnings,
        "block_count": block_count[0],
        "max_depth": max_depth[0],
        "media_count": media_count[0],
    }


def _count_html_blocks(content: str) -> int:
    return len(re.findall(
        r"<(?:h[1-6]|p|footer|table|tr|details|ul|ol|li|blockquote|aside|tg-collage|tg-slideshow|tg-document|tg-map|tg-math-block|tg-button-row|figure|hr)(?:\s[^>]*)?>",
        content,
        re.IGNORECASE,
    ))


def _max_nesting_depth(content: str) -> int:
    void = {"img", "hr", "br", "input", "tg-map", "meta", "link"}
    depth = 0
    maxd = 0
    for m in re.finditer(r"</?([a-zA-Z0-9_\-]+)(?:\s[^>]*)?(/?)>", content):
        tag = m.group(1).lower()
        if tag in void or m.group(2) == "/":
            continue
        if m.group(0).startswith("</"):
            depth = max(0, depth - 1)
        else:
            depth += 1
            maxd = max(maxd, depth)
    return maxd


def _count_media(content: str, content_type: str) -> int:
    n = len(re.findall(r"<(?:img|video|audio|tg-document)(?:\s[^>]*)?>", content, re.IGNORECASE))
    if content_type == "markdown":
        # Exclude custom emoji and time markdown syntax: ![...](tg://emoji?...) / ![...](tg://time?...)
        for m in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", content):
            url = m.group(1).strip()
            if not url.startswith(("tg://emoji", "tg://time")):
                n += 1
    return n


def _count_markdown_blocks(content: str) -> int:
    n = 0
    for para in re.split(r"\n\s*\n", content.strip()):
        if not para.strip():
            continue
        lines = [ln for ln in para.splitlines() if ln.strip()]
        special = [ln for ln in lines if ln.strip().startswith(("#", "-", "*", "+", ">", "|"))]
        n += len(special) if special else 1
    return n


def validate_rich_content(content: str, content_type: str = "markdown", is_draft: bool = False) -> Dict[str, Any]:
    """
    Validates Telegram Rich Message content against official Bot API 10.1–10.5 rules.

    :param content: Document markup in HTML, Markdown, or blocks JSON string.
    :param content_type: 'html', 'markdown', or 'blocks' (or 'json').
    :param is_draft: True for sendRichMessageDraft, False for permanent sendRichMessage.
    """
    issues: List[str] = []
    warnings: List[str] = []
    raw_char_count = len(content)

    # Blocks mode: parse JSON once and return without running HTML/Markdown regexes on raw JSON
    if content_type in ("blocks", "json"):
        try:
            parsed = json.loads(content)
        except Exception as e:
            return {
                "valid": False,
                "char_count": raw_char_count,
                "raw_char_count": raw_char_count,
                "block_count": 0,
                "nesting_depth": 0,
                "media_count": 0,
                "issues": [f"Blocks payload is not valid JSON: {e}"],
                "warnings": [],
                "is_rtl_suggested": is_persian_arabic(content),
                "is_draft": is_draft,
            }
        br = validate_rich_blocks(parsed, is_draft=is_draft)
        return {
            "valid": br["valid"],
            "char_count": raw_char_count,
            "raw_char_count": raw_char_count,
            "block_count": br["block_count"],
            "nesting_depth": br["max_depth"],
            "media_count": br["media_count"],
            "issues": br["issues"],
            "warnings": br["warnings"],
            "is_rtl_suggested": is_persian_arabic(content),
            "is_draft": is_draft,
        }

    # Warn if HTML comments are present (strip them when counting rendered text)
    if re.search(r"<!--[\s\S]*?-->", content):
        warnings.append(
            "HTML comment (<!-- ... -->) found. Telegram's Rich HTML parser does not document "
            "HTML comments — strip comments before sending to the Bot API."
        )
    content_no_comments = re.sub(r"<!--[\s\S]*?-->", "", content)

    # Character budget: Telegram counts rendered text (UTF-8 characters, incl. formula source)
    rendered_text = re.sub(r"<[^>]+>", "", content_no_comments) if content_type == "html" else content_no_comments
    char_len = len(rendered_text)

    if char_len > MAX_CHARACTERS:
        issues.append(f"Rendered character count ({char_len}) exceeds Telegram hard ceiling ({MAX_CHARACTERS} characters).")
    elif char_len > CLIENT_SAFE_THRESHOLD:
        warnings.append(
            f"Rendered character count ({char_len}) exceeds this skill's recommended safe threshold "
            f"({CLIENT_SAFE_THRESHOLD} chars — unofficial heuristic; official limit is {MAX_CHARACTERS}). "
            "Wrap secondary sections in <details> to avoid desktop client silent truncation."
        )
    if raw_char_count > MAX_CHARACTERS and char_len <= MAX_CHARACTERS:
        warnings.append(
            f"Raw markup is {raw_char_count} chars (rendered text is {char_len}); verify final rendered length stays <= {MAX_CHARACTERS}."
        )

    # Block / nesting / media limits
    block_count = _count_html_blocks(content_no_comments) if content_type == "html" else _count_markdown_blocks(content_no_comments)
    nesting_depth = _max_nesting_depth(content_no_comments) if content_type == "html" else 0
    media_count = _count_media(content_no_comments, content_type)
    if block_count > MAX_BLOCKS:
        issues.append(f"Block count ({block_count}) exceeds Telegram maximum ({MAX_BLOCKS} blocks).")
    if nesting_depth > MAX_NESTING_DEPTH:
        issues.append(f"Nesting depth ({nesting_depth}) exceeds Telegram maximum ({MAX_NESTING_DEPTH} levels).")
    if media_count > MAX_MEDIA_ATTACHMENTS:
        issues.append(f"Media attachments ({media_count}) exceed Telegram maximum ({MAX_MEDIA_ATTACHMENTS} items).")

    # <tg-thinking> restriction (drafts only)
    if re.search(r'<tg-thinking(?:\s+[^>]*)?>', content_no_comments, re.IGNORECASE) and not is_draft:
        issues.append(
            "The <tg-thinking> tag is allowed ONLY in sendRichMessageDraft (ephemeral draft streaming). "
            "It is forbidden in permanent sendRichMessage."
        )

    # Invalid web <button> tag check
    invalid_button_tags = re.findall(r'<button(?:\s+[^>]*)?>', content_no_comments, re.IGNORECASE)
    if invalid_button_tags:
        issues.append(
            f"Found {len(invalid_button_tags)} invalid web <button> tag(s). "
            "Use <tg-button> inside <tg-button-row> or <p>."
        )

    # Button rows and button attribute validation
    button_rows = re.findall(
        r'<tg-button-row(?:\s+[^>]*)?>(.*?)</tg-button-row>',
        content_no_comments,
        re.DOTALL | re.IGNORECASE,
    )
    if len(button_rows) > MAX_BUTTON_ROWS_RECOMMENDED:
        warnings.append(
            f"Button rows ({len(button_rows)}) exceed this skill's readability guideline "
            f"({MAX_BUTTON_ROWS_RECOMMENDED} rows). Official Bot API sets no per-message row cap "
            f"(only 1–{MAX_BUTTONS_PER_ROW} buttons per row)."
        )
    for row_tag in re.finditer(r'<tg-button-row\s+([^>]+)>', content_no_comments, re.IGNORECASE):
        al = re.search(r'align=["\']([^"\']+)["\']', row_tag.group(1), re.IGNORECASE)
        if al and al.group(1).lower() not in VALID_TABLE_ALIGN:
            issues.append(f"Invalid <tg-button-row> align='{al.group(1)}'. Allowed: left, center, right.")

    # Orphan <tg-button> outside <tg-button-row> or <p>
    stripped = re.sub(r'<tg-button-row(?:\s+[^>]*)?>.*?</tg-button-row>', '', content_no_comments, flags=re.DOTALL | re.IGNORECASE)
    stripped = re.sub(r'<p(?:\s+[^>]*)?>.*?</p>', '', stripped, flags=re.DOTALL | re.IGNORECASE)
    if re.search(r'<tg-button(?:\s|>)', stripped, re.IGNORECASE):
        issues.append("Orphan <tg-button> found outside <tg-button-row> or <p>.")

    for idx, row_content in enumerate(button_rows):
        tg_buttons = re.findall(r'<tg-button(?:\s+[^>]*)?>.*?</tg-button>', row_content, re.DOTALL | re.IGNORECASE)
        if len(tg_buttons) > MAX_BUTTONS_PER_ROW:
            issues.append(f"Button row {idx + 1} has {len(tg_buttons)} buttons (max allowed: {MAX_BUTTONS_PER_ROW}).")

    for btn_attr_str in re.findall(r'<tg-button\s+([^>]+)>', content_no_comments, re.IGNORECASE):
        type_match = re.search(r'type=["\']([^"\']+)["\']', btn_attr_str, re.IGNORECASE)
        btn_type = type_match.group(1).lower() if type_match else None
        style_match = re.search(r'style=["\']([^"\']+)["\']', btn_attr_str, re.IGNORECASE)
        btn_style = style_match.group(1).lower() if style_match else None

        if not btn_type:
            issues.append("<tg-button> requires a 'type' attribute.")
        elif btn_type not in VALID_BUTTON_TYPES:
            issues.append(f"Invalid button type='{btn_type}'. Allowed: {', '.join(sorted(VALID_BUTTON_TYPES))}")

        if btn_style and btn_style not in VALID_BUTTON_STYLES:
            issues.append(f"Invalid button style='{btn_style}'. Allowed: {', '.join(sorted(VALID_BUTTON_STYLES))}")

        attrs = dict(re.findall(r'([a-zA-Z_\-]+)=["\']([^"\']*)["\']', btn_attr_str))
        if btn_type in ("url", "web_app", "login_url") and not attrs.get("url"):
            issues.append(f"<tg-button type='{btn_type}'> requires a 'url' attribute.")
        if btn_type == "callback_data":
            data_val = attrs.get("data", "")
            if not data_val:
                issues.append("<tg-button type='callback_data'> requires a 'data' attribute.")
            elif len(data_val.encode("utf-8")) > 64:
                issues.append("callback_data exceeds 64 bytes (BUTTON_DATA_INVALID).")
        if btn_type == "copy_text" and not attrs.get("text"):
            issues.append("<tg-button type='copy_text'> requires a 'text' attribute.")
        if btn_style == 'link' and btn_type != 'callback_data':
            issues.append(f"style='link' is permitted ONLY for type='callback_data', not type='{btn_type}'.")

    # HTML Table validation
    for table_html in re.findall(r'<table(?:\s+[^>]*)?>.*?</table>', content_no_comments, re.DOTALL | re.IGNORECASE):
        if re.search(r'is_(?:compact|striped|bordered)=["\']true["\']', table_html, re.IGNORECASE):
            warnings.append(
                "Use HTML boolean attributes (<table bordered striped compact>) instead of JSON keys (is_compact=\"true\")."
            )
        rows = re.findall(r'<tr(?:\s+[^>]*)?>.*?</tr>', table_html, re.DOTALL | re.IGNORECASE)
        for r_idx, row in enumerate(rows):
            cells = re.findall(r'<(?:th|td)(?:\s+[^>]*)?>', row, re.IGNORECASE)
            total_cols = 0
            for cell in cells:
                colspan_match = re.search(r'colspan=["\'](\d+)["\']', cell, re.IGNORECASE)
                total_cols += int(colspan_match.group(1)) if colspan_match else 1
            if total_cols > MAX_TABLE_COLUMNS:
                issues.append(f"Table row {r_idx + 1} has {total_cols} columns (Telegram maximum: {MAX_TABLE_COLUMNS}).")

    # GFM Markdown Table validation
    if content_type == "markdown" and "|" in content_no_comments:
        lines = [
            line.strip()
            for line in content_no_comments.split("\n")
            if line.strip().startswith("|") and line.strip().endswith("|")
        ]
        if len(lines) >= 2:
            col_counts = [len(l.split("|")[1:-1]) for l in lines]
            if any(c > MAX_TABLE_COLUMNS for c in col_counts):
                issues.append(f"Markdown GFM table exceeds {MAX_TABLE_COLUMNS} columns.")
            if len(set(col_counts)) > 1:
                warnings.append("Inconsistent column count in GFM table.")

    # <details> without <summary>, <input> non-checkbox
    for d in re.finditer(r'<details(?:\s+[^>]*)?>(.*?)</details>', content_no_comments, re.DOTALL | re.IGNORECASE):
        if not re.search(r'<summary(?:\s|>)', d.group(1), re.IGNORECASE):
            warnings.append("<details> without <summary> has no visible toggle header.")
    for inp in re.finditer(r'<input\s+([^>]+)>', content_no_comments, re.IGNORECASE):
        tm = re.search(r'type=["\']([^"\']+)["\']', inp.group(1), re.IGNORECASE)
        if not tm or tm.group(1).lower() != "checkbox":
            warnings.append("<input> in a Rich Message must be type='checkbox'.")

    # Map validation (<tg-map>)
    for map_attr_str in re.findall(r'<tg-map\s+([^>]+)>', content_no_comments, re.IGNORECASE):
        if not re.search(r'lat=["\'][^"\']+["\']', map_attr_str, re.IGNORECASE) or not re.search(r'long=["\'][^"\']+["\']', map_attr_str, re.IGNORECASE):
            issues.append("<tg-map> requires both 'lat' and 'long' attributes.")
        z_match = re.search(r'zoom=["\'](-?\d+)["\']', map_attr_str, re.IGNORECASE)
        if z_match:
            z = int(z_match.group(1))
            if not (0 <= z <= MAX_MAP_ZOOM):
                issues.append(f"<tg-map> zoom={z} is out of range (official: 0–{MAX_MAP_ZOOM}).")
        w_match = re.search(r'width=["\'](\d+)["\']', map_attr_str, re.IGNORECASE)
        h_match = re.search(r'height=["\'](\d+)["\']', map_attr_str, re.IGNORECASE)
        if w_match and int(w_match.group(1)) > MAX_MAP_DIMENSION:
            issues.append(f"<tg-map> width exceeds {MAX_MAP_DIMENSION}.")
        if h_match and int(h_match.group(1)) > MAX_MAP_DIMENSION:
            issues.append(f"<tg-map> height exceeds {MAX_MAP_DIMENSION}.")
        if w_match and h_match:
            w, h = int(w_match.group(1)), int(h_match.group(1))
            if w + h > MAX_MAP_DIMENSION_SUM:
                issues.append(f"Map dimensions sum ({w + h}) exceeds {MAX_MAP_DIMENSION_SUM}.")
            if w > 0 and h > 0 and (w / h > MAX_MAP_ASPECT_RATIO or h / w > MAX_MAP_ASPECT_RATIO):
                issues.append(f"Map aspect ratio ({w}/{h}) exceeds {MAX_MAP_ASPECT_RATIO}.")

    # Date-Time (<tg-time>) validation
    for time_attr_str in re.findall(r'<tg-time\s+([^>]+)>', content_no_comments, re.IGNORECASE):
        if not re.search(r'unix=["\']\d+["\']', time_attr_str, re.IGNORECASE):
            issues.append("<tg-time> requires a numeric 'unix' attribute.")
        fmt_match = re.search(r'format=["\']([^"\']+)["\']', time_attr_str, re.IGNORECASE)
        if fmt_match and not TG_TIME_FORMAT_REGEX.match(fmt_match.group(1)):
            issues.append(
                f"Invalid <tg-time> format='{fmt_match.group(1)}'. Must match regex 'r|w?[dD]?[tT]?'."
            )

    # <tg-emoji> validation
    for em in re.finditer(r'<tg-emoji\s+([^>]+)>', content_no_comments, re.IGNORECASE):
        idm = re.search(r'emoji-id=["\']([^"\']+)["\']', em.group(1), re.IGNORECASE)
        if not idm:
            issues.append("<tg-emoji> requires an 'emoji-id' attribute.")
        elif not idm.group(1).isdigit():
            issues.append(f"<tg-emoji> emoji-id '{idm.group(1)}' must be numeric.")

    # <tg-document> validation
    for doc_attr_str in re.findall(r'<tg-document\s+([^>]+)>', content_no_comments, re.IGNORECASE):
        if not re.search(r'src=["\']([^"\']+)["\']', doc_attr_str, re.IGNORECASE):
            issues.append("<tg-document> requires a 'src' attribute (https://... or tg://document?id=...).")

    # Named HTML entity validation
    for ent in set(re.findall(r'&([a-zA-Z]+);', content_no_comments)):
        if ent.lower() not in VALID_NAMED_ENTITIES:
            warnings.append(
                f"Named entity '&{ent};' is not in Telegram's 13 supported named entities "
                f"({', '.join(sorted(VALID_NAMED_ENTITIES))}). Use a numeric entity or UTF-8 character."
            )

    # HTML tag legality & balancing (skip fenced code blocks in markdown)
    tag_check_body = content_no_comments
    if content_type == "markdown":
        tag_check_body = re.sub(r'```[\s\S]*?```', '', tag_check_body)
        tag_check_body = re.sub(r'`[^`]+`', '', tag_check_body)

    self_closing = {'img', 'hr', 'br', 'input', 'tg-map'}
    open_tags: List[str] = []
    for match in re.finditer(r'<([a-zA-Z][a-zA-Z0-9_\-]*)(?:\s+[^>]*?)?(\s*/?)>', tag_check_body):
        tag_name = match.group(1).lower()
        is_slash_closing = match.group(2).endswith('/')
        if tag_name not in VALID_HTML_TAGS:
            issues.append(f"Unsupported HTML tag <{tag_name}>. See references/api_reference.md for allowed tags.")
        if tag_name not in self_closing and not is_slash_closing:
            open_tags.append(tag_name)

    closing_tags = [t.lower() for t in re.findall(r'</([a-zA-Z][a-zA-Z0-9_\-]*)>', tag_check_body)]
    for tag in set(open_tags):
        if open_tags.count(tag) != closing_tags.count(tag):
            issues.append(f"Unbalanced HTML tag <{tag}>: {open_tags.count(tag)} open vs {closing_tags.count(tag)} close.")

    # LaTeX delimiter balancing (ignore lone price $ like $28.99)
    latex_body = content_no_comments
    if len(re.findall(r'\$\$', latex_body)) % 2 != 0:
        issues.append("Odd number of '$$'; display block LaTeX formula is unclosed.")
    latex_body = re.sub(r'\$\$.*?\$\$', '', latex_body, flags=re.DOTALL)
    latex_body = re.sub(r'(?<!\$)\$(?!\$)[^$\n]{1,500}?\$(?!\$)', '', latex_body)
    for m in re.finditer(r'\$', latex_body):
        after = latex_body[m.end():m.end() + 1]
        if after.isdigit() or after == " ":
            continue
        issues.append("Unclosed inline LaTeX formula: a '$' has no matching closing '$'.")
        break

    # Markdown syntax inside restricted HTML block tags
    if content_type == "html":
        for tag_name, inner in re.findall(r'<(p|h[1-6]|table|blockquote)(?:\s+[^>]*)?>(.*?)</\1>', content_no_comments, re.DOTALL | re.IGNORECASE):
            if re.search(r'(?:\*\*[^*]+\*\*|~~[^~]+~~|==[^=]+==|#{1,6}\s)', inner):
                warnings.append(
                    f"Markdown syntax detected inside <{tag_name}>. Markdown only parses inside "
                    "<details>, <tg-collage>, and <tg-slideshow>."
                )
                break

    # Auto-Copy check (mobile tap-to-copy recommendation)
    id_pattern = re.compile(r'(?:#?(?:INV|ORD|TRK|TXN|ID|REF)-\d{4,}|0x[a-fA-F0-9]{30,})', re.IGNORECASE)
    raw_ids = id_pattern.findall(re.sub(r'<code>.*?</code>|<pre>.*?</pre>|`[^`]+`', '', content_no_comments, flags=re.DOTALL))
    if raw_ids:
        warnings.append(
            f"Unformatted identifier '{raw_ids[0]}' found. Wrap IDs/hashes in <code> or <pre> for 1-tap mobile Auto-Copy."
        )

    return {
        "valid": len(issues) == 0,
        "char_count": char_len,
        "raw_char_count": raw_char_count,
        "block_count": block_count,
        "nesting_depth": nesting_depth,
        "media_count": media_count,
        "issues": issues,
        "warnings": warnings,
        "is_rtl_suggested": is_persian_arabic(content_no_comments),
        "is_draft": is_draft,
    }


def prepare_rich_payload(
    content,
    is_rtl: Optional[bool] = None,
    content_type: str = "markdown",
    is_draft: bool = False,
    validate: bool = True,
) -> Dict[str, Any]:
    """
    Constructs a valid single-mode InputRichMessage payload (html | markdown | blocks).
    """
    if content_type in ("blocks", "json"):
        if isinstance(content, str):
            try:
                parsed = json.loads(content)
            except Exception as e:
                raise ValueError(f"Blocks content is not valid JSON: {e}")
        else:
            parsed = content
        if isinstance(parsed, dict) and "blocks" in parsed:
            parsed = parsed["blocks"]
        if not isinstance(parsed, list):
            raise ValueError("Blocks payload must be a JSON array of blocks.")
        if validate:
            br = validate_rich_blocks(parsed, is_draft=is_draft)
            if not br["valid"]:
                raise ValueError("Content validation failed:\n" + "\n".join(br["issues"]))
        actual_rtl = is_persian_arabic(json.dumps(parsed, ensure_ascii=False)) if is_rtl is None else is_rtl
        return {"blocks": parsed, "is_rtl": bool(actual_rtl)}

    if validate:
        report = validate_rich_content(content, content_type=content_type, is_draft=is_draft)
        if not report["valid"]:
            raise ValueError("Content validation failed:\n" + "\n".join(report["issues"]))
        actual_rtl = report["is_rtl_suggested"] if is_rtl is None else is_rtl
    else:
        actual_rtl = is_persian_arabic(content) if is_rtl is None else is_rtl

    rich_dict: Dict[str, Any] = {"is_rtl": bool(actual_rtl)}
    if content_type == "markdown":
        rich_dict["markdown"] = content
    elif content_type == "html":
        rich_dict["html"] = content
    else:
        raise ValueError("content_type must be 'markdown', 'html', or 'blocks'.")
    return rich_dict


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python converter.py <file_path> [--draft] [--widget] [--blocks]")
        sys.exit(1)

    file_path = sys.argv[1]
    is_draft_mode = "--draft" in sys.argv

    if "--widget" in sys.argv:
        with open(file_path, "r", encoding="utf-8") as f:
            widget_html = f.read()
        res = validate_widget_html(widget_html)
        print("=" * 60)
        print(f"Widget Validation Report: {file_path}")
        print(
            f"Raw: {res['raw_bytes']} / {WIDGET_MAX_HTML_BYTES} bytes | "
            f"Compressed (zlib-9): {res['compressed_bytes']} / {WIDGET_MAX_COMPRESSED_BYTES} bytes"
        )
        print(
            f"Overall Status: {'✅ VALID (size/sandbox) — BLOCKED for general bots in production' if res['valid'] else '❌ VALIDATION FAILED'}"
        )
        for issue in res["issues"]:
            print(f"  - {issue}")
        for warning in res["warnings"]:
            print(f"  ⚠️ {warning}")
        print("=" * 60)
        sys.exit(0 if res["valid"] else 1)

    if "--blocks" in sys.argv:
        with open(file_path, "r", encoding="utf-8") as f:
            blocks_content = f.read()
        res = validate_rich_content(blocks_content, content_type="blocks", is_draft=is_draft_mode)
        print("=" * 60)
        print(f"Blocks Validation Report: {file_path}")
        print(f"Blocks: {res['block_count']} / {MAX_BLOCKS} | Max Depth: {res['nesting_depth']} / {MAX_NESTING_DEPTH}")
        print(f"Overall Status: {'✅ VALID' if res['valid'] else '❌ VALIDATION FAILED'}")
        for issue in res["issues"]:
            print(f"  - {issue}")
        for warning in res["warnings"]:
            print(f"  ⚠️ {warning}")
        print("=" * 60)
        sys.exit(0 if res["valid"] else 1)

    with open(file_path, "r", encoding="utf-8") as f:
        file_content = f.read()

    ext = "html" if file_path.endswith(".html") else "blocks" if file_path.endswith(".json") else "markdown"
    result = validate_rich_content(file_content, content_type=ext, is_draft=is_draft_mode)

    print("=" * 60)
    print(f"Validation Report: {file_path}")
    print(f"Content Type: {ext.upper()} | Mode: {'Ephemeral Draft (sendRichMessageDraft)' if is_draft_mode else 'Final Message (sendRichMessage)'}")
    print(f"Character Count: {result['char_count']} / {MAX_CHARACTERS}")
    print(f"Suggested Direction: {'Right-to-Left (RTL)' if result['is_rtl_suggested'] else 'Left-to-Right (LTR)'}")
    print(f"Overall Status: {'✅ VALID & STANDARD' if result['valid'] else '❌ VALIDATION FAILED'}")

    if result["issues"]:
        print("\n❌ Blocking Issues:")
        for issue in result["issues"]:
            print(f"  - {issue}")

    if result["warnings"]:
        print("\n⚠️ Warnings & Optimization Tips:")
        for warning in result["warnings"]:
            print(f"  - {warning}")
    print("=" * 60)

    if not result["valid"]:
        sys.exit(1)
