# Troubleshooting (Telegram Bot API 10.5)

Fast diagnosis for the most common Bot API errors, silent rendering bugs, and validation failures.

---

## 1. HTTP 400 API Errors

| Error / Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `400 INPUT_MEDIA_WIDGET_NOT_ALLOWED` | HTML Widgets (`sendWidget` / `InputMediaWidget`) have been **blocked for general bots in production since Nov 13, 2026** (not restored in 10.5). | Use a `sendRichMessage` fallback in production (or open a Mini App via `type="webapp"`). Keep `sendWidget` for the test server only. |
| `400 Bad Request: thinking block not allowed` | `<tg-thinking>` / `{"type": "thinking"}` was sent in `sendRichMessage` or `editMessageText`. | Use `<tg-thinking>` **only** in `sendRichMessageDraft`; remove it before sending the final message. |
| `400 Bad Request: unknown block type` in `blocks` mode | Used class-name aliases (`section_heading`, `preformatted`, `block_quotation`, `expandable_block_quotation`, `pull_quotation`, or `"type": "list_item"`). | Use exact official `type` strings: `heading`, `pre`, `blockquote`, `expandable_blockquote`, `pullquote`. Never put `"type": "list_item"` on `InputRichBlockListItem`. |
| `400 Bad Request: missing field "align"` or `"valign"` in `blocks` table | `RichBlockTableCell` requires both `align` (`left\|center\|right`) and `valign` (`top\|middle\|bottom`). | Add `"align"` and `"valign"` to every cell object in `blocks` mode, and verify with `converter.py <file> --blocks`. |
| `400 Bad Request` on `expandable_blockquote` in Bot API 10.5 `blocks` mode | Bot API 10.5 replaced `text` with `blocks: InputRichBlock[]` on `InputRichBlockExpandableBlockQuotation`. | Change `{"type": "expandable_blockquote", "text": "..."}` to `{"type": "expandable_blockquote", "blocks": [{"type": "paragraph", "text": "..."}]}`. |
| `400 Bad Request` on `pullquote` in `blocks` mode | Passed `blocks: [...]` instead of `text: RichText` on `InputRichBlockPullQuotation`. | `pullquote` takes `text` (not `blocks`) plus optional `credit`. |
| `400 Bad Request: invalid style` on `InlineKeyboardButton` | Passed `style: "link"` or `style: "default"` on `reply_markup.inline_keyboard`. | `InlineKeyboardButton` / `KeyboardButton` only accept `"primary"`, `"success"`, or `"danger"` (omit `style` for default). `"link"` exists only on Rich Message `<tg-button>`. |
| `400 Bad Request: can't parse entities` in `sendMessage` | Used legacy `parse_mode: "Markdown"` with unescaped `_`, `*`, `[` (e.g., usernames or `first_name`). | Switch to `parse_mode: "HTML"` and HTML-escape dynamic user strings (`&`, `<`, `>`). |
| `400 Bad Request` on `editMessageText` with `inline_message_id` and media | Inline edits cannot upload new files via `attach://` or fetch remote HTTP URLs inside `rich_message`. | Pre-upload media and reference it by Telegram `file_id` (`tg://photo?id=...`). |
| `400 Bad Request` on `ephemeral_parameters` | Passed `receiver_user_id` that does not match the user who clicked the button in `callback_query_id`, or omitted both `chat_id` and `callback_query_id`. | Pass `callback_query_id` alone (no `chat_id` needed), `receiver_user_id` + `chat_id`, or both only when `receiver_user_id` equals `callback_query.from.id`. |
| `400 Bad Request` on `<tg-map>` | `zoom` outside `0–24`, `width` or `height` > `10000`, `width + height > 10000`, or `width / height > 20`. | Clamp `zoom` to `0–24` and keep dimensions within bounds (e.g., `width="600" height="400"`). |

---

## 2. Visual & Rendering Pitfalls

- **Persian / Arabic / Hebrew text aligned left:** Set `"is_rtl": true` inside `rich_message`. `converter.py` automatically detects RTL characters and flags the recommended setting.
- **Table borders not showing in HTML:** Use boolean attributes `<table bordered striped compact>`, **not** `<table is_bordered="true">`.
- **`<footer>` appears below buttons:** Move `<footer>` **above** the final `<tg-button-row>` so the primary buttons anchor cleanly to the bottom of the card.
- **HTML comments (`<!-- ... -->`) render strangely or leak text:** Remove all `<!-- ... -->` comments from Rich HTML and Rich Markdown payloads before sending.
- **IBAN not auto-linked:** Bot API 10.5 supports `ton_address` and `bank_card_number`, not IBAN. Wrap IBANs in `<code>...</code>` or provide a `<tg-button type="copy" copy="...">` button.
- **Widget fails sandbox check:** Widgets must be 100% self-contained (≤ 32,768 bytes raw, ≤ 4,096 bytes zlib-compressed). Remove external `http://`/`https://` URLs, `<script src>`, external CSS `@import`, `fetch`, `XMLHttpRequest`, and `eval`.

---

## 3. Quick Local Verification

Always run the validator before calling Telegram:
```bash
python3 scripts/converter.py path/to/message.html          # Rich HTML / Markdown
python3 scripts/converter.py path/to/draft.html --draft    # Streaming draft (<tg-thinking> allowed)
python3 scripts/converter.py path/to/ast.json --blocks     # Structured JSON blocks
python3 scripts/converter.py path/to/widget.html --widget  # Widget size & sandbox check
```
