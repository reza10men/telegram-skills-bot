# Telegram Bot API 10.5 Reference (Messaging & Settings)

> Verified against official Telegram Bot API **10.5** (released November 22, 2026; 194 methods).
> See [official/README.md](official/README.md) for curated official excerpts.

---

## 1. Rich Message Methods

### `sendRichMessage`
Sends a structured Rich Message (Bot API 10.1+).

| Parameter | Type | Required | Notes |
| :--- | :--- | :--- | :--- |
| `chat_id` | Integer \| String | Conditional | Required unless `ephemeral_parameters.callback_query_id` is provided (10.4+) |
| `rich_message` | `InputRichMessage` | Yes | Exactly one of `html`, `markdown`, or `blocks` |
| `business_connection_id` | String | No | Business account connection ID |
| `message_thread_id` | Integer | No | Forum topic / thread ID |
| `direct_messages_topic_id` | Integer | No | Direct messages chat topic ID |
| `reply_parameters` | `ReplyParameters` | No | `poll_option_id` is `String` (not Integer) |
| `ephemeral_parameters` | `EphemeralParameters` | No | Private per-user delivery (10.4+) |
| `reply_markup` | `InlineKeyboardMarkup \| ReplyKeyboardMarkup \| ReplyKeyboardRemove \| ForceReply` | No | Attached below the message bubble |
| `disable_notification` | Boolean | No | Send silently |
| `protect_content` | Boolean | No | Prevent forwarding/saving |
| `allow_paid_broadcast` | Boolean | No | Allow up to 1,000 msgs/sec via Stars |
| `message_effect_id` | String | No | Message animation effect ID |
| `suggested_post_parameters` | `SuggestedPostParameters` | No | Direct messages suggested post |

### `sendRichMessageDraft`
Streams partial Rich Messages while generating a response (Bot API 10.1+; stop controls 10.3+).

| Parameter | Type | Required | Notes |
| :--- | :--- | :--- | :--- |
| `chat_id` | Integer | Yes | Private chat ID |
| `draft_id` | Integer | Yes | Unique non-zero identifier for this draft stream |
| `rich_message` | `InputRichMessage` | Yes | May include `<tg-thinking>` / `type: "thinking"` |
| `message_thread_id` | Integer | No | Forum topic ID |
| `can_stop` | Boolean | No | Shows a Stop button to the user (10.3+) |
| `keep_on_stop` | Boolean | No | Keeps partial content if user stops generation (10.3+) |

When a user taps Stop, Telegram delivers `Update.stopped_message_generation` (`MessageGenerationStopped`).

### `editMessageText` (Rich Message mode)
- Accepts `rich_message: InputRichMessage` (mutually exclusive with `text`).
- Target with `chat_id` + `message_id`, OR `inline_message_id` (for inline messages or Bot API 10.5 `callback_query_mode: "inline_message_id"`).
- Optional: `reply_markup: InlineKeyboardMarkup`, `skip_entity_detection: Boolean`, `business_connection_id: String`.
- **Inline edit restriction:** In `inline_message_id` edits, media inside `rich_message` cannot be uploaded via `attach://` or remote HTTP URLs; use existing Telegram `file_id` references (`tg://photo?id=...`). Standard chat edits (`chat_id` + `message_id`) support normal media.

---

## 2. `InputRichMessage` & Media

| Field | Type | Required | Notes |
| :--- | :--- | :--- | :--- |
| `html` | String | One of 3 | Rich HTML markup (max 32,768 rendered chars) |
| `markdown` | String | One of 3 | Rich Markdown (GFM tables, LaTeX, fenced code) |
| `blocks` | `InputRichBlock[]` | One of 3 | Structured block AST (max 500 blocks, depth ≤ 16) |
| `is_rtl` | Boolean | No | Set `true` for Persian, Arabic, Hebrew |
| `media` | `InputRichMessageMedia[]` | No | Explicit media map referenced by `html`/`markdown` (10.2+) |
| `skip_entity_detection` | Boolean | No | Disables automatic URL/mention/phone/etc. detection |

**Official Hard Limits:**
- Rendered text length: **32,768 characters**
- Total blocks: **500**
- Nesting depth: **16**
- Table columns: **20**
- Buttons per `<tg-button-row>` / `InputRichBlockButtons`: **1–8**
- `<tg-map>`: `zoom` **0–24**, `width` **0–10000**, `height` **0–10000**, `width + height <= 10000`, `width / height <= 20`

---

## 3. All 27 Official `RichText` Types

1. `plain`
2. `bold` (`<b>`)
3. `italic` (`<i>`)
4. `underline` (`<u>`)
5. `strikethrough` (`<s>`)
6. `spoiler` (`<tg-spoiler>`)
7. `date_time` (`<tg-time unix="..." format="...">`)
8. `text_mention` (`<a href="tg://user?id=...">`)
9. `subscript` (`<sub>`)
10. `superscript` (`<sup>`)
11. `marked` (`<mark>`)
12. `code` (`<code>`)
13. `custom_emoji` (`<tg-emoji emoji-id="...">`)
14. `mathematical_expression` (`<tg-math>` / `$...$`)
15. `url` (`<a href="...">`)
16. `email_address`
17. `phone_number`
18. `bank_card_number` *(auto-detected or explicit in 10.4+)*
19. `ton_address` *(added in Bot API 10.4)*
20. `mention` (`@username`)
21. `hashtag` (`#tag`)
22. `cashtag` (`$TON`)
23. `bot_command` (`/start`)
24. `anchor` (`<a name="...">`)
25. `reference` (`<a href="#...">`)
26. `icon` (`RichTextIcon` — inline icon)
27. `concat` (`RichTextConcat` — array of `RichText` segments)

> **Note:** There is no `iban` entity in Bot API 10.5. Format IBANs with `<code>` or a `type="copy"` button.

---

## 4. `InputRichBlock` JSON `type` Reference (All 24 Types)

In `blocks` mode, use these exact `type` discriminator values:

| JSON `type` | Required / Key Fields |
| :--- | :--- |
| `paragraph` | `text: RichText` |
| `heading` | `text: RichText`, `size: 1–6` |
| `pre` | `text: String`, optional `language: String` |
| `footer` | `text: RichText` |
| `divider` | *(none)* |
| `mathematical_expression` | `expression: String` |
| `anchor` | `name: String`, `text: RichText` |
| `list` | `items: InputRichBlockListItem[]` (`blocks`, optional `has_checkbox`, `is_checked`, `value: Integer`, `type: "a"\|"A"\|"i"\|"I"\|"1"`) |
| `blockquote` | `blocks: InputRichBlock[]`, optional `credit: RichText` |
| `expandable_blockquote` | `blocks: InputRichBlock[]` (**10.5 breaking**: replaced `text`), optional `credit: RichText` |
| `pullquote` | **`text: RichText`** (not `blocks`), optional `credit: RichText` |
| `collage` | `items: InputRichBlock[]`, optional `caption: RichBlockCaption` |
| `slideshow` | `items: InputRichBlock[]`, optional `caption: RichBlockCaption` |
| `table` | `rows: RichBlockTableCell[][]`, optional `caption`, `is_bordered`, `is_striped`, `is_compact`. Each cell **requires** `align` (`left\|center\|right`) and `valign` (`top\|middle\|bottom`). |
| `details` | `summary: RichText`, `blocks: InputRichBlock[]`, optional `is_open: Boolean` |
| `map` | `latitude`, `longitude`, optional `zoom` (0–24), `width`, `height`, `caption` |
| `buttons` | `buttons: RichMessageButton[]` (1–8), optional `align` (`left\|center\|right`) |
| `animation` / `audio` / `document` / `photo` / `video` / `voice_note` | Media input + optional `caption` |
| `thinking` | `text: RichText` (**`sendRichMessageDraft` only**) |

---

## 5. Buttons Reference (All 3 Systems)

### A. Rich Message Buttons (`<tg-button-row>` / `InputRichBlockButtons`)
- Row attributes: `align="left|center|right"`. Max **8 buttons per row**.
- Button attributes:
  - `type`: `"callback"` (requires `data`, 1–64 bytes) | `"url"` (requires `url`) | `"copy"` (requires `copy`, 1–256 chars) | `"webapp"` (requires `url`)
  - `style`: `"default"` | `"primary"` | `"success"` | `"danger"` | `"link"`
  - `icon-custom-emoji-id` (optional)

### B. Inline Keyboard (`reply_markup.inline_keyboard`)
- Array of rows of `InlineKeyboardButton`.
- Added in **Bot API 9.4**: optional `style` (`"primary"` | `"success"` | `"danger"`) and `icon_custom_emoji_id`.
- Note: `"link"` is **not** a valid `InlineKeyboardButton.style`.

### C. Reply Keyboard (`reply_markup.keyboard`)
- Array of rows of `KeyboardButton`.
- Added in **Bot API 9.4**: optional `style` (`"primary"` | `"success"` | `"danger"`) and `icon_custom_emoji_id`.

---

## 6. Ephemeral Messages (Bot API 10.4+)

`EphemeralParameters`:
- `receiver_user_id` (Integer, optional): target user who sees the ephemeral message.
- `callback_query_id` (String, optional): callback query being answered ephemerally.
- **Valid combinations:** Provide `receiver_user_id`, `callback_query_id`, or **both** (when both are passed, `receiver_user_id` must match the user who pressed the button). When `callback_query_id` is passed, `chat_id` on `sendMessage` / `sendRichMessage` is optional.
- `duration` (Integer, optional): lifetime in seconds.
- Editing methods: `editEphemeralMessageText` (accepts `rich_message`), `editEphemeralMessageCaption` (accepts `show_caption_above_media`), `editEphemeralMessageMedia`, `editEphemeralMessageReplyMarkup`, `deleteEphemeralMessage`.

---

## 7. HTML Widgets (`sendWidget`, Bot API 10.4) — Production Status

> **CRITICAL:** Blocked for general bots in production since **November 13, 2026** (`400 INPUT_MEDIA_WIDGET_NOT_ALLOWED`). **Not restored in Bot API 10.5.** Use only on the Telegram test server or behind a production Rich Message fallback.

- `widget`: `InputFile` or HTML string. Raw HTML ≤ **32,768 bytes**; zlib-compressed ≤ **4,096 bytes**.
- `width`: Integer (clamped to **200** – max message bubble width).
- `height`: Integer (**50–600**).
- `caption`, `parse_mode`, `caption_entities`, `show_caption_above_media`, `allow_paid_broadcast`, `reply_parameters`, `ephemeral_parameters`.
- `reply_markup`: supports **all 4 markup types** (`InlineKeyboardMarkup | ReplyKeyboardMarkup | ReplyKeyboardRemove | ForceReply`).
- Sandbox: no external network requests (`fetch`/`XMLHttpRequest`/`http://`/`https://`), no `<script src>`, no external `<link>`/`@import`, no `eval`/`Function`.

---

## 8. Bot Settings & `BotFullInfo` (Bot API 10.5)

### `setMySettings`
Programmatically updates bot configuration without BotFather:
- `can_join_groups` (Boolean)
- `can_read_all_group_messages` (Boolean)
- `supports_inline_queries` (Boolean)
- `inline_query_placeholder` (String, 0–64 chars)
- `needs_inline_query_location` (Boolean)
- `has_topics_enabled` (Boolean)
- `has_topic_sidebar` (Boolean) — shows topic list in a sidebar in private chats
- `callback_query_mode` (String) — `"message"` (default) or `"inline_message_id"` (delivers `CallbackQuery.inline_message_id` instead of `CallbackQuery.message`)

### `getMe` → `BotFullInfo`
In Bot API 10.5, `getMe` returns `BotFullInfo` (split out from `User`), adding `active_usernames`, `inline_query_placeholder`, `needs_inline_query_location`, and `has_topic_sidebar`.
