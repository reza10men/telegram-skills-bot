[🇮🇷 راهنمای فارسی (Persian Documentation)](README_FA.md)

# Telegram Bot Skills (Bot API 10.5)

> **[Installation Guide](docs/install.md)** • **[Changelog](CHANGELOG.md)** • **[Audit Report](REVIEW_REPORT.md)**

Production-ready AI agent skills, validators, publishers, and templates for building **Telegram Bot API 10.5** bots and hosting them on **Telegram Serverless (`tgcloud`)**.

> **Skill Rename Notice (December 9, 2026):** The messaging skill previously located at `skills/telegram-skills-bot/` has been renamed to **`skills/telegram-bot-messaging/`** so the skill name no longer collides with the repository slug (`reza10men/telegram-skills-bot`). See [CHANGELOG.md](CHANGELOG.md) for migration steps.

---

## Two Companion Skills

| Skill | Folder | Scope |
| :--- | :--- | :--- |
| **`telegram-bot-messaging`** | `skills/telegram-bot-messaging/` | **What your bot sends & Bot API 10.5 config:** Rich Messages (`html`, `markdown`, `blocks`), styled buttons across all 3 Telegram button systems, tables, LaTeX math, AI streaming drafts (`can_stop`/`keep_on_stop`), ephemeral replies, HTML widgets (with production fallback), `setMySettings` & `BotFullInfo`, validator (`converter.py`), and CLI publisher (`publish.py`). |
| **`telegram-serverless`** | `skills/telegram-serverless/` | **Where your bot runs:** `tgcloud` CLI, V8 isolate handlers, Mini App serverless endpoints (`Telegram.WebApp.Serverless.call`), managed SQLite (`sdk/db`), and zero-dependency V8 Rich Message helper (`serverless_rich_lib.js`). |

---

## Bot API 10.5 Highlights & Critical Status

- **Bot Settings (`setMySettings` & `BotFullInfo`):** Programmatically configure inline mode, privacy mode, group-add permissions, `has_topic_sidebar`, and `callback_query_mode` (`message` vs `inline_message_id`). `getMe` now returns `BotFullInfo`.
- **Rich Messages (`10.1`–`10.5`):** Up to **32,768 rendered characters**, **500 blocks**, **16 nesting levels**, **20 table columns**, and **8 buttons per `<tg-button-row>`**.
  - *Bot API 10.5 breaking `blocks` change:* `InputRichBlockExpandableBlockQuotation` (`type: "expandable_blockquote"`) now takes `blocks: InputRichBlock[]` instead of `text`.
  - *Unofficial UX heuristics:* Splitting above ~8,000 characters or capping at ~10 button rows are optional mobile-readability guidelines in this skill, not Telegram API limits.
- **Three Colored Button Systems:** Rich Message buttons (`<tg-button-row>`, styles `default|primary|success|danger|link`), Inline Keyboards (`reply_markup.inline_keyboard`), and Reply Keyboards (`reply_markup.keyboard`). Both `reply_markup` systems support colored `primary`/`success`/`danger` styles since **Bot API 9.4** (they are **not** monochrome).
- **Ephemeral Messages & New Entities (`10.4`):** Private per-user replies (`ephemeral_parameters`, optional `chat_id` when `callback_query_id` is passed), `editEphemeralMessageText` with `rich_message`, and `ton_address` / `bank_card_number` entities (27 official `RichText` types; no `iban` entity).
- **HTML Widgets Production Status (`sendWidget`):** **Blocked for general bots in production since November 13, 2026** (`400 INPUT_MEDIA_WIDGET_NOT_ALLOWED`; **not** restored in 10.5). Keep `sendWidget` for the Telegram test server and always ship a `sendRichMessage` fallback in production.

---

## Quick Start

### 1. Install into Claude Code (or Cursor / Codex / OpenClaw)

```bash
# Linux / macOS / Git Bash
bash install/install.sh

# Windows PowerShell (from repo root)
.\install\install.ps1

# Windows Command Prompt / double-click
install\install.bat
```

### 2. Validate Templates Locally

```bash
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/invoice_receipt.html
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/ai_streaming_draft.html --draft
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/blocks_example.json --blocks
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/widget.html --widget
```

### 3. Publish via CLI or Run on Telegram Serverless

| Workflow | Best For | Entry Point |
| :--- | :--- | :--- |
| **CLI Publisher (`publish.py`)** | Testing templates, CI announcements, one-off broadcasts, `setMySettings` | `skills/telegram-bot-messaging/scripts/publish.py` |
| **Telegram Serverless (`tgcloud`)** | Always-on bots, webhooks, Mini App endpoints, managed SQLite | `skills/telegram-serverless/templates/starter/` + `serverless_rich_lib.js` |

### 4. Build Distributable Skill Archives

```bash
python3 package.py
# Produces dist/telegram-bot-messaging-skill.zip and dist/telegram-serverless-skill.zip
```

---

## Bundled Templates (13 Verified Examples)

Located in `skills/telegram-bot-messaging/scripts/templates/`:
- **HTML Rich Messages:** `invoice_receipt.html`, `ecommerce_product.html`, `coupon_card.html`, `rates_dashboard.html`, `ai_report.html`, `ephemeral_callback_reply.html`, `ton_bank_card.html`
- **Streaming Draft (`--draft`):** `ai_streaming_draft.html`
- **Markdown Rich Messages:** `article_fa.md`, `scientific_paper.md`, `quote_rich_message.md`
- **JSON Blocks AST (`--blocks`):** `blocks_example.json`
- **HTML Widget (`--widget`, test server only):** `widget.html`

---

## Repository Structure

```text
telegram-skills-bot/
├── skills/
│   ├── telegram-bot-messaging/   # SKILL.md, references/, scripts/, templates/
│   └── telegram-serverless/      # SKILL.md, references/serverless.md, templates/
├── install/                      # install.sh, install.ps1, install.bat
├── docs/                         # install.md, QUICK_START.txt, Rich Messages.md, plans/
├── package.py                    # Builds dist/*-skill.zip archives
├── CHANGELOG.md                  # Release history & migration notes
├── REVIEW_REPORT.md              # Full Bot API 10.5 audit & overhaul report
└── LICENSE                       # MIT License
```

---

## License

MIT — see [LICENSE](LICENSE).
