# Security TODO — rotate these yourself

Two tokens were pasted in chat during the build. They are **not** in git history (scan below), but treat them as exposed and rotate both. I will not do the rotation for you — only the account owner can.

## 1. Hugging Face token (account `VIshwesh2006`)

1. Go to https://huggingface.co/settings/tokens
2. Find the token created during this project, click **Revoke**.
3. Create a new **write** token named e.g. `mcpilot-upload`.
4. Put it only in the local gitignored `.env` as `HF_TOKEN=...` (never commit, never paste in chat again — use your password manager / shell env).
5. Verify: `uv run --no-sync python scripts/upload_hf.py --help` runs, and a no-op `HfApi().whoami()` with the new token returns `VIshwesh2006`.

## 2. OpenRouter key

1. Go to https://openrouter.ai/settings/keys
2. Disable/revoke the exposed key. (Note: its $0.11213325 credits were fully consumed by the discarded paid-Gemini attempt, so the balance is $0 — rotation is about preventing future misuse, e.g. if credits are later added.)
3. If you still need OpenRouter, create a fresh key with a small spending limit and store it as `OPENROUTER_API_KEY` in local `.env` only.
4. Verify balance: `GET https://openrouter.ai/api/v1/credits` with the new key returns 200.

## 3. Confirmations (already verified by the agent, 2026-12-12)

- `.env` is gitignored: `git check-ignore -v .env` → `.gitignore:8:.env  .env`
- `.env` is not tracked: `git ls-files .env` → (empty)
- Git-history secret scan (whole history, counts only — no secret printed):

```bash
git log --all -p --no-color | grep -cE 'sk-or-v1-[A-Za-z0-9]{8,}'   # 0
git log --all -p --no-color | grep -cE 'hf_[A-Za-z0-9]{20,}'        # 0
git log --all -p --no-color | grep -cE 'BEGIN [A-Z ]*PRIVATE KEY'   # 0
```

Result at scan time: **0 / 0 / 0**. Re-run after rotation if you want to confirm again. The full-history scan is what matters — a working-tree grep alone would miss older commits.

## 4. Hygiene going forward

- Keep `.env` out of every commit (`git status` before committing; `.env.example` contains names only).
- Prefer short-lived/scoped tokens (HF fine-grained tokens, OpenRouter per-key limits).
- If a key is ever pasted anywhere again, assume compromise even if it "looks private."
