# Installation & Setup: Telegram Bot Skills

This guide explains how to install and configure both skills in this repository (**`telegram-bot-messaging`** and **`telegram-serverless`**) across AI agent environments including **Claude Code**, **Cursor**, **Windsurf**, **Codex**, **OpenClaw**, and **Hermes Agent**.

> **Migration note:** In December 2026, `skills/telegram-skills-bot/` was renamed to `skills/telegram-bot-messaging/` so the skill name no longer collides with the repository name. If you installed an earlier version, remove `~/.claude/skills/telegram-skills-bot/` after installing the updated skills.

---

## 1. Global Installation in Claude Code (Recommended)

Claude Code automatically discovers skills located in `~/.claude/skills/` across all projects.

### Automated 1-Click Installation

- **Windows:** Double-click `install\install.bat` (or run `.\install\install.ps1` in PowerShell from the repository root).
- **Linux / macOS / Git Bash:**
  ```bash
  bash install/install.sh
  ```

This installs both companion skills:
1. **`telegram-bot-messaging`** — Bot API 10.5 messaging: Rich Messages (HTML/Markdown/JSON blocks), styled buttons across all 3 Telegram button systems, AI streaming drafts, ephemeral replies, widgets (with production fallback), `setMySettings`/`BotFullInfo`, validator, and CLI publisher.
2. **`telegram-serverless`** — `tgcloud` CLI, V8 isolate handlers, Mini App serverless endpoints, and managed SQLite.

### Manual Installation

```bash
# Linux / macOS:
mkdir -p ~/.claude/skills
cp -r skills/telegram-bot-messaging ~/.claude/skills/
cp -r skills/telegram-serverless ~/.claude/skills/

# Windows (PowerShell):
Copy-Item -Recurse -Force skills\telegram-bot-messaging "$HOME\.claude\skills\"
Copy-Item -Recurse -Force skills\telegram-serverless "$HOME\.claude\skills\"
```

---

## 2. Project-Level Installation in Claude Code

Run from the repository root to scope the skills to a single project:

```bash
mkdir -p .claude/skills
cp -r skills/telegram-bot-messaging .claude/skills/
cp -r skills/telegram-serverless .claude/skills/
```

---

## 3. Cursor & Windsurf Integration

Copy the instructions from `skills/telegram-bot-messaging/SKILL.md` (and optionally `skills/telegram-serverless/SKILL.md`) into your project rules:
- **Cursor:** `.cursor/rules/telegram-bot-messaging.mdc`
- **Windsurf:** `.windsurfrules`

---

## 4. OpenClaw Agent Installation

```bash
mkdir -p ~/.openclaw/workspace/skills
cp -r skills/telegram-bot-messaging ~/.openclaw/workspace/skills/
cp -r skills/telegram-serverless ~/.openclaw/workspace/skills/
```

Ensure `channels.telegram.capabilities.inlineButtons` is configured in `openclaw.json`:
```json
{
  "channels": {
    "telegram": {
      "capabilities": {
        "inlineButtons": "all"
      }
    }
  }
}
```

---

## 5. Bot API Credentials Setup (Optional for CLI Publishing)

To publish directly via `scripts/publish.py`, run from `skills/telegram-bot-messaging/`:

```bash
cp .env.example .env
```

Set your credentials in `.env` (never commit `.env`):
```bash
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID="@your_channel_or_chat_id"
```

---

## 6. Telegram Serverless Deployment (Optional)

Prerequisites: **Node.js 18+** and **Serverless enabled in @BotFather** (bot → Serverless → on).

```bash
npm create @tgcloud/bot my-bot
cd my-bot
npx tgcloud login
cp ../skills/telegram-serverless/templates/serverless_rich_lib.js tgcloud/lib/rich.js
npx tgcloud run handlers/message '{ chat: { id: 1 }, text: "hi" }'
npx tgcloud push
npx tgcloud migrate
```

Full reference: [skills/telegram-serverless/references/serverless.md](../skills/telegram-serverless/references/serverless.md).

---

## 7. Verification & Health Check

Run from the repository root:

```bash
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/invoice_receipt.html
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/ai_streaming_draft.html --draft
python3 skills/telegram-bot-messaging/scripts/converter.py skills/telegram-bot-messaging/scripts/templates/blocks_example.json --blocks
```

All three commands should exit `0` with `Overall Status: ✅ VALID`.
