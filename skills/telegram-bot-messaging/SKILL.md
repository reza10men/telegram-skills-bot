---
name: telegram-bot-messaging
description: Build, validate, and send Telegram Bot API 10.5 messages — Rich Messages (HTML, Markdown, JSON blocks), styled buttons across all three Telegram button systems, tables, LaTeX math, AI streaming drafts, ephemeral replies, HTML widgets (with production fallback), and bot settings (setMySettings/BotFullInfo). Use for designing message payloads, choosing Bot API methods, and validating templates; use telegram-serverless for tgcloud hosting, V8 isolates, and SQLite.
---

# Telegram Bot Messaging (Bot API 10.5)

Covers **what** your Telegram bot sends and how it configures its Bot API 10.5 behavior. For **where** your bot runs (`tgcloud` CLI, V8 isolates, Mini App endpoints, managed SQLite), use the companion skill **`telegram-serverless`**.

> Verified against official Telegram Bot API **10.5** (released November 22, 2026; 194 methods). Official limits are cited directly; skill-level UX heuristics are explicitly marked *(unofficial heuristic)*.

---

## Quick Start

1. **Choose the right method & format** using the decision tables below.
2. **Author or adapt a template** from `scripts/templates/` (13 verified examples covering HTML, Markdown, JSON `blocks`, streaming drafts, ephemeral replies, and widgets).
3. **Validate locally** before sending:
   ```bash
   python3 scripts/converter.py scripts/templates/invoice_receipt.html
   python3 scripts/converter.py scripts/templates/ai_streaming_draft.html --draft
   python3 scripts/converter.py scripts/templates/blocks_example.json --blocks
   python3 scripts/converter.py scripts/templates/widget.html --widget
   ```
4. **Publish** (requires `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in `.env` or CLI flags):
   ```bash
   python3 scripts/publish.py --file scripts/templates/invoice_receipt.html --chat-id <CHAT_ID>
   ```
   To run inside a `telegram-serverless` bot, import `templates/serverless_rich_lib.js` from the `telegram-serverless` skill.

---

## Hard Rules (Single Source of Truth)

1. **Exact Rich Message limits (official):** max **32,768 characters** (rendered text), max **500 blocks**, max **16 nesting levels**, max **20 table columns**, max **8 buttons per `<tg-button-row>`**.
2. **Never invent unofficial caps as official rules:** Recommend splitting above ~8,000 characters or limiting to ~10 button rows only as *(unofficial UX heuristics)*, never as Telegram API limits.
3. **HTML Widgets are blocked in production:** Since **November 13, 2026** (Bot API 10.4; **not** restored in 10.5), `sendWidget` / `InputMediaWidget` returns `400 INPUT_MEDIA_WIDGET_NOT_ALLOWED` for general bots in production. Always ship a Rich Message (`sendRichMessage`) fallback in production; treat widgets as test-server / future-use only.
4. **Three distinct button systems — never mix them:**
   - **Rich Message buttons** (`<tg-button-row>` / `InputRichBlockButtons`) live *inside* the message body, have `style="default|primary|success|danger|link"` and `type="callback|url|copy|webapp"`.
   - **Inline keyboard** (`reply_markup: { inline_keyboard }`) sits *below* the message bubble; supports `style: "primary"|"success"|"danger"` (added in Bot API **9.4** — **not** monochrome!) and `icon_custom_emoji_id`.
   - **Reply keyboard** (`reply_markup: { keyboard }`) replaces the user's input keyboard; also supports `style: "primary"|"success"|"danger"` (9.4).
   - **Never** put `<tg-button-row>` inside `reply_markup`, and **never** put `style="link"` on `InlineKeyboardButton` (only Rich Message buttons have `style="link"`).
5. **Bottom Action Bar rule:** Place `<footer>` **above** the final `<tg-button-row>` (or omit `<footer>` if buttons are the bottom bar). Never put `<footer>` below the final `<tg-button-row>`.
6. **`<tg-thinking>` is draft-only:** `InputRichBlockThinking` / `<tg-thinking>` is valid **only** in `sendRichMessageDraft`. Sending it in `sendRichMessage` or `editMessageText` fails.
7. **Exact JSON `type` strings in `blocks` mode:** Use official Bot API 10.5 `type` strings — `heading` (not `section_heading`), `pre` (not `preformatted`), `blockquote` (not `block_quotation`), `expandable_blockquote` (not `expandable_block_quotation`), `pullquote` (not `pull_quotation`).
8. **Bot API 10.5 breaking `blocks` change:** `InputRichBlockExpandableBlockQuotation` (`type: "expandable_blockquote"`) takes `blocks: InputRichBlock[]` (not `text`). Meanwhile `InputRichBlockPullQuotation` (`type: "pullquote"`) takes `text: RichText` (not `blocks`).
9. **`InputRichBlockListItem` is not a typed block:** Never pass `"type": "list_item"` on list items. Optional `type` on `InputRichBlockListItem` is the ordered-list marker: `"a"`, `"A"`, `"i"`, `"I"`, or `"1"` (all strings).
10. **Table cells in `blocks` mode require `align` & `valign`:** Every `RichBlockTableCell` MUST include `"align": "left"|"center"|"right"` and `"valign": "top"|"middle"|"bottom"`. In HTML, `<table>` attributes are boolean (`bordered`, `striped`, `compact`), not `is_bordered=`.
11. **RTL support:** Set `"is_rtl": true` on `InputRichMessage` whenever content contains Persian, Arabic, or Hebrew characters.
12. **No HTML comments in Rich Messages:** Strip `<!-- ... -->` comments from Rich HTML and Rich Markdown payloads before sending; they are not part of Telegram's Rich Message parser.
13. **Map & Entity accuracy:** `<tg-map>` `zoom` is **0–24** (not 13–20), `width` and `height` each `0–10000`, `width + height <= 10000`, `width / height <= 20`. Use `ton_address` for TON addresses and `bank_card_number` for card numbers (Bot API 10.4; never invent an `iban` entity).

---

## Decision Tables

### 1. Choosing the Right Method

| Goal | Method | Key Parameters |
| :--- | :--- | :--- |
| Short plain text / simple alert (< 4,096 chars, no tables/math/layouts) | `sendMessage` | `text`, `parse_mode: "HTML"`, optional `reply_markup` |
| Structured card, report, receipt, table, LaTeX, collage, inline buttons | `sendRichMessage` | `rich_message: { html \| markdown \| blocks, is_rtl, media }` |
| Live AI token streaming with thinking indicator & stop button | `sendRichMessageDraft` | `draft_id`, `rich_message`, `can_stop`, `keep_on_stop` (10.3+) |
| Private per-user reply inside a group or to a button tap | `sendRichMessage` / `sendMessage` | `ephemeral_parameters: { receiver_user_id \| callback_query_id, duration }` (10.4+) |
| Update an existing rich message or inline message | `editMessageText` | `chat_id` + `message_id` (or `inline_message_id`), `rich_message` |
| Update an ephemeral rich message | `editEphemeralMessageText` | `ephemeral_message_id`, `rich_message` (10.4+) |
| Interactive custom HTML/CSS/JS micro-app in chat | `sendWidget` (**test server only**) | **Blocked in production since Nov 13, 2026** — use `sendRichMessage` fallback |
| Configure bot inline mode, privacy, group-add, topic sidebar, callback mode | `setMySettings` (10.5) | `has_topic_sidebar`, `callback_query_mode`, `can_join_groups`, etc. |
| Inspect bot's own full settings & active usernames | `getMe` (10.5) | Returns `BotFullInfo` (split from `User` in 10.5) |

### 2. Three Button Systems (Disambiguation)

| System | Where It Lives | Colored Styles | Extra Capabilities |
| :--- | :--- | :--- | :--- |
| **Rich Message Buttons** (`<tg-button-row>` / `InputRichBlockButtons`) | Inside message body (between blocks) | `default`, `primary`, `success`, `danger`, `link` | `type="callback\|url\|copy\|webapp"`, `align="left\|center\|right"`, max 8/row |
| **Inline Keyboard** (`reply_markup.inline_keyboard`) | Attached below message bubble | `primary`, `success`, `danger` *(Bot API 9.4)* | `callback_data`, `url`, `web_app`, `copy_text`, `icon_custom_emoji_id`, works with `sendMessage`, `sendRichMessage`, `sendWidget` |
| **Reply Keyboard** (`reply_markup.keyboard`) | Replaces chat input bar | `primary`, `success`, `danger` *(Bot API 9.4)* | Sends text message or requests contact/location/poll/users/chat |

**Right vs. Wrong:**
```html
<!-- RIGHT: Rich Message button row inside body, footer above buttons -->
<footer>Order #1042 • <tg-time unix="1765280000" format="dT">Dec 9, 2026</tg-time></footer>
<tg-button-row align="center">
  <tg-button type="callback" style="primary" data="pay:1042">Pay Now</tg-button>
  <tg-button type="copy" style="link" copy="ORD-1042">Copy ID</tg-button>
</tg-button-row>
```
```html
<!-- WRONG: footer below button row + invalid style="link" on reply_markup -->
<tg-button-row><tg-button type="callback" data="pay:1042">Pay</tg-button></tg-button-row>
<footer>Order #1042</footer>
```

### 3. Choosing `InputRichMessage` Mode

| Mode | Best For | Gotchas |
| :--- | :--- | :--- |
| `html` | Cards, receipts, dashboards, RTL layouts, tables with `bordered`/`striped`/`compact`, `<tg-button-row>`, `<details>`, `<tg-time>` | Strip `<!-- comments -->`; escape `<`, `>`, `&` in dynamic user text |
| `markdown` | Long-form articles, AI answers, math (`$...$`, `$$...$$`), GFM tables, code blocks | No `<tg-button-row>` or `<tg-map>` natively without HTML/blocks |
| `blocks` | Strictly typed programmatic ASTs | Use exact 24 `type` strings; `RichBlockTableCell` requires `align` & `valign`; `expandable_blockquote` uses `blocks` (10.5); `pullquote` uses `text` |

---

## Bot API 10.4–10.5 Essential Patterns

- **Streaming AI replies:** Stream partial `InputRichMessage` updates via `sendRichMessageDraft` with a stable non-zero `draft_id`. Use `<tg-thinking>...</tg-thinking>` while reasoning, set `can_stop: true` (and optionally `keep_on_stop: true`) to receive `Update.stopped_message_generation`, then finalize with `sendRichMessage` (removing `<tg-thinking>`).
- **Ephemeral callback replies (10.4):** When replying privately to a button click, pass `ephemeral_parameters: { callback_query_id }` — `chat_id` is optional when `callback_query_id` is provided. Passing both `receiver_user_id` and `callback_query_id` is valid only if `receiver_user_id` matches the user who pressed the button.
- **Bot Settings (10.5):** Use `setMySettings` to toggle `has_topic_sidebar`, `callback_query_mode` (`"message"` vs `"inline_message_id"`), `inline_query_placeholder`, `needs_inline_query_location`, `can_join_groups`, `can_read_all_group_messages`, and `supports_inline_queries`. Read them back from `getMe` (`BotFullInfo`).

---

## Scripts & References

- **Validator:** `scripts/converter.py` — validates HTML, Markdown, JSON `blocks` (`--blocks`), drafts (`--draft`), and widgets (`--widget`).
- **Publisher:** `scripts/publish.py` — sends/edits Rich Messages, streams drafts, tests widgets, and calls `setMySettings` / `getMe` via Bot API.
- **Templates:** `scripts/templates/` — 13 ready-to-use examples (`article_fa.md`, `scientific_paper.md`, `quote_rich_message.md`, `ai_report.html`, `ai_streaming_draft.html`, `coupon_card.html`, `ecommerce_product.html`, `ephemeral_callback_reply.html`, `invoice_receipt.html`, `rates_dashboard.html`, `ton_bank_card.html`, `blocks_example.json`, `widget.html`).
- **Deep References:**
  - [references/api_reference.md](references/api_reference.md) — Exact Bot API 10.5 method signatures, types, 27 `RichText` entities, 24 `InputRichBlock` schemas, `EphemeralParameters`, `setMySettings`, `BotFullInfo`.
  - [references/decision_matrix.md](references/decision_matrix.md) — Detailed scenario routing, layout patterns, and unofficial UX heuristics.
  - [references/troubleshooting.md](references/troubleshooting.md) — Common HTTP 400 errors, rendering pitfalls, and fixes.
  - [references/official/README.md](references/official/README.md) — Indexed official Bot API 10.1–10.5 excerpts.
