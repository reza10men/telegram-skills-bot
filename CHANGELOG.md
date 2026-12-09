# Changelog

All notable changes to **Telegram Bot Skills** (`reza10men/telegram-skills-bot`) are documented in this file.

## [2.0.0] — 2026-12-09 (Bot API 10.5 Overhaul & Skill Restructure)

Verified end-to-end against official **Telegram Bot API 10.5** (released November 22, 2026; 194 methods).

### Breaking Changes & Migration
- **Renamed primary skill:** `skills/telegram-skills-bot/` → **`skills/telegram-bot-messaging/`** (frontmatter `name: telegram-bot-messaging`) so the skill name no longer collides with the repository slug.
  - **Migration:** Run `bash install/install.sh` (or `.\install\install.ps1` / `install\install.bat`), then remove the legacy `~/.claude/skills/telegram-skills-bot/` folder if present to avoid duplicate skill loading.
  - Packaged archive renamed from `dist/telegram-skills-bot-skill.zip` → `dist/telegram-bot-messaging-skill.zip`.
- **Bot API 10.5 `InputRichBlockExpandableBlockQuotation` (`blocks` mode):** Updated `converter.py`, `blocks_example.json`, `api_reference.md`, and `06_rich_blocks_catalog.md` to require `blocks: InputRichBlock[]` instead of `text` (and exact `"type": "expandable_blockquote"`).
- **Stricter `converter.py --blocks` validation:** Previously, invalid JSON or wrong `InputRichBlock` `type` strings only logged warnings or passed silently. `converter.py --blocks` now exits non-zero on malformed JSON, non-official `type` aliases (`section_heading`, `preformatted`, `block_quotation`, `expandable_block_quotation`, `pull_quotation`, `list_item`), missing `RichBlockTableCell` `align`/`valign`, `pullquote` using `blocks`, `expandable_blockquote` using `text`, or `thinking` in final messages.

### Fixed (Code & Templates)
- **`converter.py`:** Removed duplicate `validate_rich_blocks()` execution and dead code; prevented `--blocks` mode from falling through into HTML/LaTeX regexes; added `<tg-map>` `zoom` (`0–24`) and individual `width`/`height` (`0–10000`) checks; aligned `validate_widget_html()` docstring with sandbox rules; rejected `thinking` blocks in final `--blocks` payloads.
- **`publish.py`:** Fixed `--no-validate` / `validate=False` (previously ignored by `prepare_rich_payload()`); fixed `send_telegram_widget()` minimum width check (`width < 200` per Bot API 10.4) and added `parse_mode`, `show_caption_above_media`, `allow_paid_broadcast`; added `inline_message_id`, `reply_markup`, and `skip_entity_detection` to `edit_telegram_rich_message()`.
- **`blocks_example.json`:** Fixed invalid `"type": "list_item"` on `InputRichBlockListItem`, added required `align` and `valign` to all `RichBlockTableCell` entries, and verified all 24 official `InputRichBlock` `type` strings.
- **Rich Message templates (10 files):** Stripped unsupported `<!-- ... -->` HTML comments from Rich HTML/Markdown templates; fixed `coupon_card.html` text/button ordering ("buttons above" vs buttons below `<footer>`); standardized bot placeholders to `ExampleShopBot`.
- **`serverless_rich_lib.js` & `starter/handlers/message.js`:** Aligned `needsRtl()` threshold to `> 0` RTL chars (matching `converter.py`); fixed `<table>` attribute check (`is_bordered=` instead of warning on omitted `bordered`), `colspan`-aware column counting, `<footer>` placement above `<tg-button-row>` in invoice builder, rendered-text character counting in `assertRichContent()`, `<tg-thinking>` with attributes, and single-quoted `style='link'`; migrated `starter/handlers/message.js` from legacy `parse_mode: "Markdown"` to HTML-escaped `parse_mode: "HTML"`.
- **Installers & packager:** Updated `package.py`, `install/install.sh`, `install/install.ps1`, and `install/install.bat` for `telegram-bot-messaging`; fixed `install.sh` self-test ignoring non-zero exit codes; added `.tgcloud/` and `node_modules/` to `.gitignore`.

### Restructured & Synced (Docs & Skills)
- **Principled Single-Source-of-Truth Skill Architecture:** Distilled `skills/telegram-bot-messaging/SKILL.md` from ~1,000 lines to 121 lines and `skills/telegram-serverless/SKILL.md` from 470 lines to 106 lines, eliminating duplicated rules and scrambled section numbering while keeping deep schemas in `references/`.
- **Official Bot API 10.5 Corrections:** Fixed `sendWidget.reply_markup` (all 4 markup types), `EphemeralParameters` (`receiver_user_id` + `callback_query_id` rules), `ReplyParameters.poll_option_id` (`String`), 27 `RichText` types (was 26), `InputRichBlockPullQuotation` (`text: RichText`, not `blocks`), `InputRichBlockListItem.type` (`"a"|"A"|"i"|"I"|"1"`), `editMessageText` media upload restriction (inline edits only), and `02–05` official reference root-relative links.
- **Privacy & Repo Hygiene:** Replaced all leaked private identifiers (`[redacted-bot]`, `[redacted-shop-bot]`, `[redacted-shop]`, `[redacted-code]`, `[redacted-id]`, `[redacted-channel]`) with generic placeholders across all docs and templates.
- **Bilingual Sync:** Synced `README.md` and `README_FA.md` 1-to-1, updated `docs/install.md` and `docs/QUICK_START.txt` with `install/` script paths and both skills, and explicitly labeled the ~8,000-character and ~10-button-row tips as unofficial skill heuristics.

## [1.0.0] — Earlier Baseline (commit `0aed6b0`)
- Initial public release of `telegram-skills-bot` and `telegram-serverless` skills with validator, CLI publisher, templates, and bilingual documentation.
