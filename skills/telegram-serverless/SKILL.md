---
name: telegram-serverless
description: Build, configure, test locally, and deploy bots on Telegram Serverless (tgcloud CLI, V8 isolates, Mini App serverless endpoints, managed SQLite with Drizzle ORM, scheduled tasks, and zero-config webhooks). Use for hosting, runtime handlers, database schemas, and deployment; use telegram-bot-messaging for Bot API 10.5 message design, Rich Messages, buttons, and validation.
---

# Telegram Serverless (`tgcloud`)

Covers **where** your Telegram bot runs: the `tgcloud` CLI, V8 isolate runtime, Mini App serverless endpoints, managed SQLite (`sdk/db`), and cron tasks. For **what** your bot sends (Bot API 10.5 Rich Messages, styled buttons, streaming drafts, ephemeral replies, `setMySettings`), use the companion skill **`telegram-bot-messaging`**.

> **Verification Note:** Mini App client integration (`Telegram.WebApp.Serverless.call(name[, input][, callback])`, `EndpointError`, `UNAUTHORIZED`) is verified against the official Telegram Mini Apps documentation (`core.telegram.org/bots/webapps`). The `tgcloud` CLI, V8 isolate runtime, and `sdk/db` Drizzle DSL specifications in this skill are documented in [references/serverless.md](references/serverless.md) and should be cross-checked against your installed `tgcloud` CLI version (`tgcloud --help`).

---

## Quick Start

1. **Scaffold from starter template** (`templates/starter/`) or initialize a project:
   ```bash
   tgcloud init my-bot
   cd my-bot
   tgcloud login
   ```
2. **Develop & test locally:**
   ```bash
   tgcloud dev
   ```
3. **Apply database migrations & deploy:**
   ```bash
   tgcloud db push
   tgcloud deploy
   ```

---

## Hard Rules (Single Source of Truth)

1. **V8 isolate runtime — no Node.js built-ins:** Do **not** import `fs`, `path`, `http`, `child_process`, `crypto` (Node module), or native binaries. Use Web Standards (`fetch`, Web Crypto `crypto.subtle`, `URL`, `TextEncoder`) and `sdk/*` modules.
2. **Always HTML-escape dynamic user input:** Never use legacy `parse_mode: "Markdown"` with user-provided strings like `from.first_name` (underscores and brackets break parsing). Use `parse_mode: "HTML"` with `escapeHtml()` or send Rich Messages via `templates/serverless_rich_lib.js`.
3. **Never hardcode secrets:** Store bot tokens, API keys, and webhook secrets in `tgcloud secret set <KEY>` and read them from `env` — never commit `.env` or real tokens.
4. **Always validate Mini App endpoint callers:** Endpoints invoked via `Telegram.WebApp.Serverless.call(...)` receive verified user context from Telegram; still enforce authorization checks before mutating user-owned SQLite rows.
5. **Keep Rich Message rules in sync with `telegram-bot-messaging`:**
   - Set `is_rtl: true` when Persian/Arabic/Hebrew characters are present (`needsRtl()` checks `> 0` RTL chars).
   - Place `<footer>` **above** `<tg-button-row>` (Bottom Action Bar rule).
   - Never send `<tg-thinking>` in `sendRichMessage` (drafts only).
   - Never rely on `sendWidget` in production (blocked since Nov 13, 2026; use Rich Message fallback).
6. **Stay within isolate execution budgets:** Keep handler logic fast, offload long-running AI generation to streaming drafts (`sendRichMessageDraft`), and avoid unbounded in-memory state (persist state in managed SQLite).

---

## Project Layout (`templates/starter/`)

```text
my-bot/
├── tgcloud.json            # App name, entry points, cron schedules, bindings
├── src/
│   ├── index.js            # Update router (messages, callbacks, commands)
│   ├── db/schema.js        # Drizzle SQLite tables
│   └── endpoints/          # Mini App RPC endpoints (Telegram.WebApp.Serverless.call)
└── handlers/
    ├── message.js          # Safe HTML message handler (uses escapeHtml)
    └── callback.js         # Callback query handler
```

---

## Core Workflow Patterns

### 1. Sending Rich Messages from a Serverless Handler
Copy `templates/serverless_rich_lib.js` into your project:
```js
import { sendRichMessage, escapeHtml, buildInvoiceHtml } from "./serverless_rich_lib.js";

const html = buildInvoiceHtml({
  title: "Order #1042",
  items: [{ name: "Pro Plan", qty: 1, price: "$19" }],
  total: "$19",
  orderId: "1042",
  supportUrl: "https://t.me/ExampleSupportBot",
});

await sendRichMessage(botToken, chatId, html);
```

### 2. Calling a Serverless Endpoint from a Telegram Mini App (Verified WebApps API)
```js
Telegram.WebApp.Serverless.call("getUserProfile", { includeOrders: true }, (error, result) => {
  if (error) {
    // Handle EndpointError (e.g., error.code === "UNAUTHORIZED")
    console.error(error.code, error.message);
    return;
  }
  console.log(result);
});
```

### 3. Managed SQLite (`sdk/db`) & Cron Tasks
- Define tables in `src/db/schema.js`, push schema changes with `tgcloud db push`, and query via Drizzle ORM helpers from `sdk/db`.
- Register scheduled jobs in `tgcloud.json` under `schedules` / `crons` for periodic broadcasts, cleanup, or rate updates.

---

## Templates & Deep Reference

- **Rich Message Helper Library:** [templates/serverless_rich_lib.js](templates/serverless_rich_lib.js) — zero-dependency V8-safe `sendRichMessage`, `sendRichMessageDraft`, `assertRichContent`, `escapeHtml`, `needsRtl`, and card builders (invoice, report, dashboard).
- **Starter Project:** `templates/starter/` — runnable scaffold with `tgcloud.json`, message/callback handlers, and SQLite schema.
- **Full CLI, V8 Runtime & `sdk/db` Reference:** [references/serverless.md](references/serverless.md).
- **Companion Messaging Skill:** [../telegram-bot-messaging/SKILL.md](../telegram-bot-messaging/SKILL.md).
