# Audit & Overhaul Review Report — Telegram Bot Skills (2026-12-09)

- **Baseline Audited:** `reza10men/telegram-skills-bot` (commit `0aed6b0`, 49 files)
- **Ground Truth Reference:** Official Telegram Bot Docs pack (`telegram-official-docs/`, 24 files, 14,055 lines, **Bot API 10.5** released November 22, 2026; 194 methods)
- **Overhaul Date:** December 9, 2026

---

## 1. Inventory of Every File Audited (49 Input Files)

### Root & Packaging (6 files)
1. `.gitignore` — updated (added `.tgcloud/`, `node_modules/`)
2. `LICENSE` — verified MIT; untouched
3. `README.md` — rewritten & synced 1-to-1 with `README_FA.md`
4. `README_FA.md` — rewritten & synced 1-to-1 with `README.md`
5. `package.py` — updated for `telegram-bot-messaging` + clean archive exclusions
6. *(Added at root)* `CHANGELOG.md`, `REVIEW_REPORT.md`

### Installers & Top-Level Docs (7 files)
7. `install/install.sh` — updated skill name, strict shell flags, honest self-test exit check, legacy rename notice
8. `install/install.ps1` — updated skill name, exit code check, legacy rename notice
9. `install/install.bat` — updated skill name, exit code check, legacy rename notice
10. `docs/QUICK_START.txt` — fixed missing `install/` prefix, added `telegram-serverless`, updated skill name
11. `docs/install.md` — fixed missing `install/` prefix, updated skill name & verification commands
12. `docs/Rich Messages.md` — fixed API inaccuracies, footer placement, missing buttons in §7.4, and leaked private IDs
13. `docs/plans/2026-10-29-telegram-buttons-disambiguation.md` — preserved as historical archive with 2026-12-09 rename note

### Skill 1: `skills/telegram-bot-messaging/` (formerly `skills/telegram-skills-bot/`, 31 files)
14. `.env.example` — audited (clean placeholders; retained)
15. `SKILL.md` — restructured from ~1,000 lines to 121 lines (single-source-of-truth entry point)
16. `references/api_reference.md` — rewritten against Bot API 10.5 (fixed 5 schema errors)
17. `references/decision_matrix.md` — rewritten (de-duplicated; unofficial heuristics labeled)
18. `references/troubleshooting.md` — rewritten (accurate HTTP 400 table & fixes)
19–29. `references/official/` (`README.md` + `01`–`10` official excerpts) — fixed dead paths in `README.md`, fixed 5 errors in `06_rich_blocks_catalog.md`, fixed root-relative `/bots/api/...` links in `02`–`05`
30. `scripts/converter.py` — rewritten (fixed validation bugs & false negatives)
31. `scripts/publish.py` — rewritten (fixed `--no-validate`, widget width/params, edit params)
32–44. `scripts/templates/` (all 13 templates: `ai_report.html`, `ai_streaming_draft.html`, `article_fa.md`, `blocks_example.json`, `coupon_card.html`, `ecommerce_product.html`, `ephemeral_callback_reply.html`, `invoice_receipt.html`, `quote_rich_message.md`, `rates_dashboard.html`, `scientific_paper.md`, `ton_bank_card.html`, `widget.html`) — fixed `blocks_example.json`, fixed `coupon_card.html`, stripped HTML comments from 10 Rich Message templates, standardized placeholders

### Skill 2: `skills/telegram-serverless/` (5 files)
45. `SKILL.md` — restructured from 470 lines to 106 lines; updated cross-link to `telegram-bot-messaging`; added explicit verification note
46. `references/serverless.md` — audited in full (kept intact; unverified `tgcloud`/V8/Drizzle claims flagged in §6 below)
47. `templates/serverless_rich_lib.js` — fixed 7 logic/regex/template bugs
48–49. `templates/starter/` (including `handlers/message.js` and starter config/schema files) — fixed legacy `parse_mode: "Markdown"` injection crash in `handlers/message.js`

---

## 2. Bugs, Outdated Claims, Contradictions & Confusion Traps Fixed

**Summary by Severity:** **4 Breaking** • **12 Wrong-Output** • **7 Confusing** • **4 Cosmetic** (**27 total**)

| # | Severity | File + Section | Official Docs Say (Pack File + Section) | What Was Changed |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Breaking** | `converter.py`, `blocks_example.json`, `06_rich_blocks_catalog.md` | `04b-bot-api-part2.md` (`InputRichBlock`): exact JSON `type` strings are `heading`, `pre`, `blockquote`, `expandable_blockquote`, `pullquote` (24 types total), NOT class-name aliases (`section_heading`, `preformatted`, `block_quotation`, `expandable_block_quotation`, `pull_quotation`). | Enforced all 24 exact `type` strings in `converter.py`, updated `06_rich_blocks_catalog.md` with an explicit `JSON type` column, and verified `blocks_example.json`. |
| 2 | **Breaking** | `blocks_example.json`, `converter.py`, `SKILL.md` §5.2, `06_rich_blocks_catalog.md` | `04b-bot-api-part2.md` line 2783 (`InputRichBlockListItem`): not a block with `"type": "list_item"`; optional `type` is `"a"`, `"A"`, `"i"`, `"I"`, or `"1"` (all strings). | Removed `"type": "list_item"` from `blocks_example.json`; fixed `converter.py` to validate `InputRichBlockListItem` properly; corrected all docs. |
| 3 | **Breaking** | `blocks_example.json`, `converter.py` | `04b-bot-api-part2.md` line 2486 (`RichBlockTableCell`): `align` (`left\|center\|right`) and `valign` (`top\|middle\|bottom`) are **required** fields. | Added `align` & `valign` to all cells in `blocks_example.json` and made `converter.py --blocks` reject cells missing either field. |
| 4 | **Breaking** | `SKILL.md` §5.2, `06_rich_blocks_catalog.md` | `04b-bot-api-part2.md` line 2917 (`InputRichBlockPullQuotation`): takes `text: RichText` (NOT `blocks: InputRichBlock[]`). Meanwhile `InputRichBlockExpandableBlockQuotation` takes `blocks` (10.5 breaking change). | Corrected schema in `SKILL.md`, `api_reference.md`, `06_rich_blocks_catalog.md`, and added strict `blocks` vs `text` checks in `converter.py`. |
| 5 | **Wrong-Output** | `converter.py` (`validate_rich_content`, `validate_rich_blocks`, `validate_widget_html`) | `04a`/`04b` (`InputRichMessage`, `InputRichBlockMap`, `InputRichBlockThinking`): `zoom` 0–24, `width`/`height` 0–10000, `thinking` draft-only. | Removed duplicate `validate_rich_blocks()` calls & dead code; made malformed JSON in `--blocks` fail hard; stopped `--blocks` from falling through into HTML/LaTeX regexes; rejected `thinking` in final `--blocks`; added `<tg-map>` `zoom`/`width`/`height` checks; aligned widget docstring. |
| 6 | **Wrong-Output** | `publish.py` (`prepare_rich_payload`, `send_telegram_widget`, `edit_telegram_rich_message`) | `04a-bot-api-part1.md` line 4043 (`sendWidget`: `width` clamped to 200–max bubble width, supports `parse_mode`, `show_caption_above_media`, `allow_paid_broadcast`); `04b` (`editMessageText`: `inline_message_id`, `reply_markup`, `skip_entity_detection`). | Fixed `--no-validate` / `validate=False` bypass; enforced `width < 200` and added missing params in `send_telegram_widget()`; added missing params to `edit_telegram_rich_message()`. |
| 7 | **Wrong-Output** | `serverless_rich_lib.js` | Official RTL, table, button, and `thinking` rules (`04a`/`04b`). | Fixed `needsRtl()` (`> 0` instead of `> 10`), `<table>` check (`is_bordered=` instead of requiring `bordered`), `colspan`-aware column count, `<footer>` above `<tg-button-row>` in invoice builder, rendered-text char count in `assertRichContent()`, `<tg-thinking ...>` with attributes, and single-quoted `style='link'`. |
| 8 | **Wrong-Output** | `starter/handlers/message.js` | `04a` (`Formatting options`): legacy `Markdown` breaks on unescaped `_`, `*`, `[` in user names. | Switched to `parse_mode: "HTML"` with `escapeHtml(from.first_name)`. |
| 9 | **Wrong-Output** | `SKILL.md` §10.1/10.2/10.4, `docs/Rich Messages.md` §7.1/7.2, `coupon_card.html` | Skill's own Bottom Action Bar rule + `coupon_card.html` text referencing "buttons above" when buttons were below `<footer>`. | Moved `<footer>` above `<tg-button-row>` in all examples and fixed `coupon_card.html` text/layout. |
| 10 | **Wrong-Output** | `SKILL.md` §3.4, `api_reference.md` §4.4 | `04a-bot-api-part1.md` line 4043 (`sendWidget`): `reply_markup` accepts all 4 markup types (`InlineKeyboardMarkup \| ReplyKeyboardMarkup \| ReplyKeyboardRemove \| ForceReply`), not only `InlineKeyboardMarkup`. | Updated `api_reference.md` and `SKILL.md` to allow all 4 markup types. |
| 11 | **Wrong-Output** | `SKILL.md` §3.8 | `04a-bot-api-part1.md` line 684 (`ReplyParameters`): `poll_option_id` is `String`, not `number`. | Fixed type to `String` in `api_reference.md`. |
| 12 | **Wrong-Output** | `api_reference.md` §5 | `04a-bot-api-part1.md` line 694 (`EphemeralParameters`): `receiver_user_id`, `callback_query_id`, or both are allowed (if both, `receiver_user_id` must match button presser). | Removed self-contradiction ("exactly one" vs "if both") and documented exact Bot API 10.4 rule. |
| 13 | **Wrong-Output** | `api_reference.md` §6.1 | `04b-bot-api-part2.md` line 2186 (`RichText`): **27** official types, not 26. | Corrected count and enumerated all 27 official `RichText` types. |
| 14 | **Wrong-Output** | `docs/Rich Messages.md` lines 47 & 152 | `04b-bot-api-part2.md` line 1259 (`editMessageText` media upload restriction applies to `inline_message_id` edits, not all edits); `04a` (`sendRichMessage`: `chat_id` optional when `ephemeral_parameters.callback_query_id` is set). | Corrected both statements in `docs/Rich Messages.md` and `api_reference.md`. |
| 15 | **Wrong-Output** | 10 Rich Message templates (`scripts/templates/*.html`, `*.md`) | `04a`/`04b` (Rich HTML/Markdown spec does not document `<!-- ... -->` comments). | Stripped HTML comments from all 10 Rich Message templates (kept `widget.html` clean). |
| 16 | **Wrong-Output** | `install/install.sh` line 46 | Self-test ran `converter.py ... \|\| true` and always printed "passed". | Fixed `install.sh` (and `.ps1`/`.bat`) to inspect real exit code. |
| 17 | **Confusing** | `SKILL.md` (1,000 lines) + `api_reference.md` + `decision_matrix.md` + `troubleshooting.md` | Model-confusion trap: rules repeated in 4 files with scrambled numbering (`3.1, 3.2, 3.3, 3.7, 3.8, 3.4, 3.5, 3.6`) and contradictory claims. | Restructured to single-source-of-truth framework (`SKILL.md` 121 lines + focused `references/`). |
| 18 | **Confusing** | `SKILL.md`, `README_FA.md`, `decision_matrix.md` | `04a` (official limit is 32,768 chars; no 8,000-char or 10-button-row API cap). | Explicitly labeled ~8,000-char split and ~10-button-row cap as *(unofficial UX heuristics)*. |
| 19 | **Confusing** | `README.md` vs `README_FA.md` | Bot API 9.4 colored `reply_markup`, 10.4 `ton_address`/`bank_card_number`, 10.5 `setMySettings`/`BotFullInfo`, Nov 13 widget block. | Synced `README.md` and `README_FA.md` 1-to-1 with complete Bot API 10.5 coverage. |
| 20 | **Confusing** | `docs/QUICK_START.txt`, `docs/install.md` | Missing `install/` path prefix for `install.bat`/`install.ps1`; `QUICK_START.txt` omitted `telegram-serverless`. | Fixed all script paths and documented both skills. |
| 21 | **Confusing** | `docs/Rich Messages.md` §7.4 | Footer asked user to tap buttons below when no `<tg-button-row>` existed. | Added matching `<tg-button-row>` below `<footer>`. |
| 22 | **Confusing** | `skills/telegram-serverless/SKILL.md` (470 lines) | Overlapping messaging guidance and stale `telegram-skills-bot` reference. | Distilled to 106 lines focused strictly on runtime/hosting, linking to `telegram-bot-messaging`. |
| 23 | **Confusing** | `references/official/README.md` & `02`–`05_*.md` | Dead `docs/telegram_official_docs/*` paths and broken root-relative `/bots/api/...` links. | Fixed local index links and converted `/bots/api/...` to `https://core.telegram.org/bots/api/...`. |
| 24 | **Cosmetic** | `docs/Rich Messages.md`, `templates/*`, `docs/*` | Leaked private identifiers (`[redacted-bot]`, `[redacted-shop-bot]`, `[redacted-shop]`, `[redacted-code]`, `[redacted-id]`, `[redacted-channel]`, `[redacted-shop-bot]`). | Replaced every occurrence with neutral placeholders (`ExampleShopBot`, `123456789`, `SAVE20`, `فروشگاه نمونه`). |
| 25 | **Cosmetic** | `06_rich_blocks_catalog.md` | Out-of-order section headings (`### 5.` before `### 4.`). | Fixed heading numbering (`1`–`5`). |
| 26 | **Cosmetic** | `.gitignore` | Missing `.tgcloud/` and `node_modules/`. | Added both entries. |
| 27 | **Cosmetic** | `docs/plans/2026-10-29-telegram-buttons-disambiguation.md` | Historical plan still showed old skill folder paths. | Added dated rename header note while preserving historical archive. |

---

## 3. Naming Decision

- **Repository Slug (unchanged):** `reza10men/telegram-skills-bot` (Project display title: **Telegram Bot Skills**)
- **Chosen Skill 1 Name:** **`telegram-bot-messaging`** (renamed from `telegram-skills-bot`, originally `telegram-rich-messages`)
- **Skill 2 Name (unchanged):** **`telegram-serverless`**
- **Justification:** Creates a clean, non-overlapping mental model — **`telegram-bot-messaging`** governs *what* the bot sends and its Bot API 10.5 configuration (Rich Messages, all 3 button systems, streaming drafts, ephemeral replies, widgets/fallbacks, `setMySettings`/`BotFullInfo`), while **`telegram-serverless`** governs *where* the bot runs (`tgcloud` CLI, V8 isolates, Mini App endpoints, managed SQLite).
- **Rejected Alternatives:**
  - `telegram-skills-bot` — collides with the GitHub repository name and sounds like a bot itself rather than a messaging skill.
  - `telegram-rich-messages` — too narrow; hides Bot API 9.4 styled `reply_markup`, 10.4 ephemeral/widget APIs, and 10.5 `setMySettings`/`BotFullInfo`.
  - `telegram-bot-api` — collides with Telegram's official product name.
  - `telegram-bot-ui` — too narrow; misses `setMySettings`, `BotFullInfo`, and CLI publishing.

---

## 4. Restructure Map & Single Source of Truth

| Concern | Single Source of Truth | Moved / Removed Duplication |
| :--- | :--- | :--- |
| Core messaging hard rules, 3-button disambiguation, method/mode routing, quick CLI | `skills/telegram-bot-messaging/SKILL.md` (121 lines) | Cut from ~1,000 lines; removed duplicated API tables, long HTML examples, and scrambled §3 numbering |
| Exact Bot API 10.5 method params, 27 `RichText` types, 24 `InputRichBlock` schemas, `EphemeralParameters`, `setMySettings`, `BotFullInfo` | `skills/telegram-bot-messaging/references/api_reference.md` | Consolidated from scattered `SKILL.md` sections |
| Scenario routing & explicitly labeled unofficial UX heuristics (~8k chars, ~10 button rows) | `skills/telegram-bot-messaging/references/decision_matrix.md` | Separated heuristics from official API limits |
| HTTP 400 error diagnosis & rendering pitfalls | `skills/telegram-bot-messaging/references/troubleshooting.md` | Consolidated anti-patterns & fixes |
| Curated official Bot API 10.1–10.5 excerpts | `skills/telegram-bot-messaging/references/official/` | Fixed index & links |
| Serverless runtime rules, `tgcloud` quick start, Mini App `Serverless.call` | `skills/telegram-serverless/SKILL.md` (106 lines) | Cut from 470 lines; full CLI/Drizzle reference stays in `references/serverless.md` |

---

## 5. Tests Run & Exact Results

### A. Python Syntax Check
```bash
python3 -m py_compile skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/publish.py package.py
```
- **Result:** Exit `0` — all 3 scripts compiled cleanly.

### B. `converter.py` Against All 13 Templates
```bash
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/<file> [--draft|--blocks|--widget]
```
| Template | Flags | Exit Code | Status |
| :--- | :--- | :---: | :--- |
| `ai_report.html` | *(none)* | 0 | `✅ VALID & STANDARD` (951 / 32768 chars, RTL) |
| `ai_streaming_draft.html` | `--draft` | 0 | `✅ VALID & STANDARD` (364 / 32768 chars, RTL) |
| `article_fa.md` | *(none)* | 0 | `✅ VALID & STANDARD` (1747 / 32768 chars, RTL) |
| `blocks_example.json` | `--blocks` | 0 | `✅ VALID` (14 / 500 blocks, depth 2 / 16) |
| `coupon_card.html` | *(none)* | 0 | `✅ VALID & STANDARD` (577 / 32768 chars, RTL) |
| `ecommerce_product.html` | *(none)* | 0 | `✅ VALID & STANDARD` (680 / 32768 chars, RTL) |
| `ephemeral_callback_reply.html` | *(none)* | 0 | `✅ VALID & STANDARD` (168 / 32768 chars, LTR) |
| `invoice_receipt.html` | *(none)* | 0 | `✅ VALID & STANDARD` (645 / 32768 chars, RTL) |
| `quote_rich_message.md` | *(none)* | 0 | `✅ VALID & STANDARD` (157 / 32768 chars, LTR) |
| `rates_dashboard.html` | *(none)* | 0 | `✅ VALID & STANDARD` (396 / 32768 chars, RTL) |
| `scientific_paper.md` | *(none)* | 0 | `✅ VALID & STANDARD` (1811 / 32768 chars, RTL) |
| `ton_bank_card.html` | *(none)* | 0 | `✅ VALID & STANDARD` (208 / 32768 chars, LTR) |
| `widget.html` | `--widget` | 0 | `✅ VALID (size/sandbox) — BLOCKED for general bots in production` (764 raw / 547 zlib bytes) |

### C. Negative Validation Tests (10/10 Rejected as Expected)
Verified `converter.py` exits `1` on: `section_heading` alias, `"type": "list_item"`, table cell missing `align`/`valign`, `thinking` in final `--blocks`, `<tg-thinking>` in final HTML, `pullquote` using `blocks`, `expandable_blockquote` using `text` (10.5 breaking), `<tg-map zoom="25">`, malformed JSON in `--blocks`, and external `fetch()` in `--widget`.

### D. Packaging, Installers, Links & Hygiene Checks
- `python3 package.py` — Exit `0`; built `dist/telegram-bot-messaging-skill.zip` (31 files, 67,850 bytes) and `dist/telegram-serverless-skill.zip` (6 files, 32,641 bytes) with zero `__pycache__`/`.pyc` junk (`dist/` cleaned before final ZIP).
- `bash -n install/install.sh` — Exit `0`; all 3 installers (`install.sh`, `install.ps1`, `install.bat`) reference both `telegram-bot-messaging` and `telegram-serverless`.
- Markdown relative-link checker across all 25 `.md` files — **0 broken links**.
- Privacy & known-wrong-claim grep across entire repo — **0 unexpected hits** for `[redacted]`, `[redacted-channel]`, `[redacted]`, `[redacted-id]`, `[redacted-channel]`, `[redacted-code]`, `[redacted-shop-bot]`, `docs/telegram_official_docs`, and unguarded `expandable_block_quotation`.
- `SKILL.md` line counts: `telegram-bot-messaging/SKILL.md` = **121 lines**; `telegram-serverless/SKILL.md` = **106 lines** (both well under 500 lines).

---

## 6. Unverified Claims (Not in `telegram-official-docs/`)

The official docs pack (`05-bots-webapps-mini-apps.md`, lines 420 & 835–870) **verifies** the Mini App client API: `Telegram.WebApp.Serverless.call(name[, input][, callback])` and `EndpointError` / `UNAUTHORIZED`.

The following claims in `skills/telegram-serverless/references/serverless.md` (and summarized in `skills/telegram-serverless/SKILL.md`) are **not covered in `telegram-official-docs/`** and could **not** be independently verified offline:
1. Exact `tgcloud` CLI subcommands, flags, and config schema (`tgcloud.json`, `tgcloud init/login/dev/run/push/deploy/migrate/secret`).
2. V8 isolate runtime limits (CPU/memory/execution timeouts) and `sdk/*` import paths (`sdk/db`).
3. Managed SQLite Drizzle ORM DSL helpers and migration behavior.
4. `@BotFather` Serverless toggle UI flow and CLI access token provisioning steps.

An explicit verification note has been placed at the top of `skills/telegram-serverless/SKILL.md` directing users to confirm CLI flags against their installed `tgcloud --help`.

---

## 7. Deliberately Unchanged Items

- **`LICENSE` (MIT):** Kept byte-for-byte identical as required.
- **`skills/telegram-serverless/references/serverless.md`:** Preserved intact because it documents `tgcloud` internals outside the official Bot API pack; rather than guessing or fabricating edits, unverified items are flagged explicitly above.
- **`docs/plans/2026-10-29-telegram-buttons-disambiguation.md`:** Kept as a historical design archive (with a 2026-12-09 rename note added at the top).
- **`telegram-official-docs/`:** Treated strictly as read-only ground truth and excluded from the output ZIP.
