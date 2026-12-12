# New session handover — Divisha Business OS

## Start here
Open a new chat inside the existing divisha-saas Project. Attach this handover bundle or the Markdown documents. Paste the prompt in NEW_CHAT_PROMPT.txt. Keep old chat as evidence. Do not assume GitHub has uncommitted changes.

## First owner commands (read-only)
```bash
cd "$HOME/Documents/2026 claude/divisha-org dec 2026/frontend"
ss -ltn | grep -E ':3101|:8765'
find ../tests -maxdepth 4 -type f
find tests -maxdepth 3 -type f
git status --short --branch
git rev-parse HEAD
git diff --stat
git diff --check
git ls-files --others --exclude-standard
ls -lh /tmp/divisha-runtime.G6W54g
```
Empty port output expected. Missing evidence directory must be reported, not invented. Inspect root tests before deleting anything. Review logs for secrets before sharing. Preserve evidence outside /tmp if available. Supply current relevant source/diff or sanitized local snapshot (exclude .git, .env, credentials, databases, node_modules, .next, .venv and generated caches). GitHub read-only access may supplement but cannot replace local changes.

## Continuation order
1. R6.5.8 cleanup and evidence review; reconcile exact runner and draft README.
2. Framework compatibility and security review of WeakMap request lifecycle and URL/contract policies; add targeted regression if gaps require it.
3. Actual Django integration using correct local PostgreSQL configuration; test platform/business/tenant pages, metadata, favicon, navigation, login links and negative cases. Rebuild Next with actual API origin 127.0.0.1:8000, not mock 8765. Use owner .env and interactive password; never disclose credentials.
4. Finish D permanent tests, TypeScript/build, Django/browser smoke and final review; then E dual-engine, F hosted, G documentation and acceptance per backlog.

Owner prefers Roman Hindi + English technical terminology, precise commands, learning-oriented explanations, quality-first. Do not repeat successful experiments without a specific regression reason. Do not commit/push/merge/deploy without explicit approval. Report actual evidence, blockers and decisions.
