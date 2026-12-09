@echo off
chcp 65001 >nul
echo ==========================================================
echo   Telegram Bot Skills Installer for Claude Code
echo ==========================================================
echo.

set "CLAUDE_SKILLS=%USERPROFILE%\.claude\skills"
set "BOT_TARGET=%CLAUDE_SKILLS%\telegram-bot-messaging"
set "SERVERLESS_TARGET=%CLAUDE_SKILLS%\telegram-serverless"
set "LEGACY_BOT_TARGET=%CLAUDE_SKILLS%\telegram-skills-bot"
set "PROJECT_ROOT=%~dp0.."

echo [*] Installing telegram-bot-messaging...
if not exist "%BOT_TARGET%" mkdir "%BOT_TARGET%"
xcopy /E /I /Y "%PROJECT_ROOT%\skills\telegram-bot-messaging" "%BOT_TARGET%" >nul

echo [*] Installing telegram-serverless...
if not exist "%SERVERLESS_TARGET%" mkdir "%SERVERLESS_TARGET%"
xcopy /E /I /Y "%PROJECT_ROOT%\skills\telegram-serverless" "%SERVERLESS_TARGET%" >nul

if exist "%LEGACY_BOT_TARGET%" (
    echo [NOTE] Legacy folder detected at %LEGACY_BOT_TARGET%. Remove it to avoid duplicate skill loading.
)

echo [*] Running self-test validator...
where python >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    python "%BOT_TARGET%\scripts\converter.py" "%BOT_TARGET%\scripts\templates\article_fa.md" >nul 2>&1
    if %ERRORLEVEL% EQU 0 (
        echo [OK] Self-test passed successfully!
    ) else (
        echo [WARN] Self-test reported an error.
    )
)

echo.
echo ==========================================================
echo   [SUCCESS] Skills installed successfully!
echo ==========================================================
echo.
echo Available skills:
echo   /telegram-bot-messaging  - Bot API 10.5 Rich Messages, buttons, streaming, ephemeral, settings
echo   /telegram-serverless     - tgcloud CLI, V8 handlers, Mini App endpoints, managed SQLite
echo ==========================================================
echo.
pause
