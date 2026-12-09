#!/usr/bin/env bash
# ==============================================================================
# Telegram Bot Skills Installer for Claude Code & AI Agents
# Installs both telegram-bot-messaging and telegram-serverless skills
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "${SCRIPT_DIR}")"
CLAUDE_SKILLS="${HOME}/.claude/skills"
BOT_TARGET="${CLAUDE_SKILLS}/telegram-bot-messaging"
SERVERLESS_TARGET="${CLAUDE_SKILLS}/telegram-serverless"
LEGACY_BOT_TARGET="${CLAUDE_SKILLS}/telegram-skills-bot"

echo "=========================================================="
echo "Installing Telegram Bot Skills into Claude Code..."
echo "=========================================================="

# 1. Install telegram-bot-messaging
if [ -d "${PROJECT_ROOT}/skills/telegram-bot-messaging" ]; then
    echo "[*] Installing telegram-bot-messaging..."
    mkdir -p "${BOT_TARGET}"
    cp -rf "${PROJECT_ROOT}/skills/telegram-bot-messaging/"* "${BOT_TARGET}/"
    echo "[OK] Installed to: ${BOT_TARGET}"
else
    echo "[ERROR] Missing ${PROJECT_ROOT}/skills/telegram-bot-messaging"
    exit 1
fi

# 2. Install telegram-serverless
if [ -d "${PROJECT_ROOT}/skills/telegram-serverless" ]; then
    echo "[*] Installing telegram-serverless..."
    mkdir -p "${SERVERLESS_TARGET}"
    cp -rf "${PROJECT_ROOT}/skills/telegram-serverless/"* "${SERVERLESS_TARGET}/"
    echo "[OK] Installed to: ${SERVERLESS_TARGET}"
else
    echo "[ERROR] Missing ${PROJECT_ROOT}/skills/telegram-serverless"
    exit 1
fi

# Warn if legacy folder name exists from an earlier version
if [ -d "${LEGACY_BOT_TARGET}" ]; then
    echo "[NOTE] Legacy skill folder detected at ${LEGACY_BOT_TARGET}."
    echo "       Remove it to avoid duplicate skill loading: rm -rf \"${LEGACY_BOT_TARGET}\""
fi

# 3. Self-test
if command -v python3 >/dev/null 2>&1; then
    PYTHON_CMD="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_CMD="python"
else
    PYTHON_CMD=""
fi

if [ -n "${PYTHON_CMD}" ] && [ -f "${BOT_TARGET}/scripts/converter.py" ]; then
    echo "[*] Running self-test validator..."
    if ${PYTHON_CMD} "${BOT_TARGET}/scripts/converter.py" "${BOT_TARGET}/scripts/templates/article_fa.md" >/dev/null 2>&1; then
        echo "[OK] Self-test passed successfully!"
    else
        echo "[WARN] Self-test reported an error. Run manually:"
        echo "       ${PYTHON_CMD} \"${BOT_TARGET}/scripts/converter.py\" \"${BOT_TARGET}/scripts/templates/article_fa.md\""
    fi
fi

echo "=========================================================="
echo "Installation complete! Installed skills:"
echo "  /telegram-bot-messaging  (Bot API 10.5: Rich Messages, buttons, streaming, ephemeral, settings)"
echo "  /telegram-serverless     (tgcloud CLI, V8 isolates, Mini App endpoints, managed SQLite)"
echo "=========================================================="
