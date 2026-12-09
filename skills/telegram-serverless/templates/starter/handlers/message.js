// ============================================================================
// tgcloud/handlers/message.js — Incoming Message Handler
// ----------------------------------------------------------------------------
// Routing:
//   Telegram routes incoming updates to the matching handler in tgcloud/handlers/.
//   The default export is invoked with:
//     - arg1: The unwrapped payload (here, the Telegram Message object)
//     - arg2: The context object `ctx` (e.g. ctx.update.update_id)
//
// Hard constraints:
//   - Runtime has NO filesystem (no fs) and NO npm packages.
//   - Relative imports must include .js extension.
//   - Every db call is asynchronous — always use `await`.
// ============================================================================

import { api, db } from 'sdk';
import { sql } from 'sdk/db';
import { users } from '../schema.js';

const escHtml = (s) =>
  String(s ?? '').replace(/[&<>"]/g, (c) =>
    ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export default async function (message, ctx) {
  const chatId = message.chat.id;
  const from = message.from;

  // Skip updates without sender info (e.g. channel posts)
  if (!from) return;

  const fullName = [from.first_name, from.last_name].filter(Boolean).join(' ') || 'Anonymous';

  // Upsert user profile in platform-managed SQLite
  await db.insert(users)
    .values({
      tgId: from.id,
      name: fullName,
      lang: from.language_code || 'en',
    })
    .onConflictDoUpdate({
      target: users.tgId,
      set: {
        name: fullName,
        updatedAt: sql`(unixepoch())`,
      },
    })
    .run();

  const text = (message.text || '').trim();

  if (text === '/start') {
    await api.sendMessage({
      chat_id: chatId,
      text: `👋 Hello ${from.first_name || 'friend'}! Welcome to Telegram Serverless.\n\n` +
            `Your backend is executing inside a lightweight V8 isolate on Telegram's infrastructure.`,
    });
    return;
  }

  if (text === '/me') {
    await api.sendMessage({
      chat_id: chatId,
      text: `👤 <b>User Info</b>\n` +
            `• ID: <code>${escHtml(from.id)}</code>\n` +
            `• Name: ${escHtml(from.first_name || 'Anonymous')}\n` +
            `• Language: ${escHtml(from.language_code || 'n/a')}`,
      parse_mode: 'HTML',
    });
    return;
  }

  // Echo reply
  await api.sendMessage({
    chat_id: chatId,
    text: `You said: "${text || '(non-text message)'}"\n(update ID: ${ctx.update?.update_id ?? 'n/a'})`,
  });
}
