# Eyewright label audit page on the tailnet

Date: 2026-12-08
Repo: eyewright
Commits: `0e6d752` packet, `8d7c8fb` claim ledger, `9e5888d` page and server

## What is live

- URL: `https://dt-001.tail3a2e92.ts.net:8451/`
- Tailnet only, HTTPS, port 8451.
- Served by `bench/audit/serve_audit.py` on `127.0.0.1:8451`.
- Fronted by `tailscale serve --bg --https=8451 http://127.0.0.1:8451`.
- Existing dt serve ports were checked first; 8451 was free.

## Page behavior

- 100 blind decisions, one per case, 25 per workflow, question types cycled.
- Gold is in `bench/audit/key.jsonl`, never served.
- Keys 1 to 4 label and advance. Left and Right move. U unmarks. Enter skips.
- localStorage persists per origin.
- "Save to desktop" POSTs all rows to `/labels`. The server validates every
  (case_id, question) pair against the key, writes `labels.json` atomically, and
  keeps a timestamped backup in `backups/`.
- "Download labels" remains as a fallback.

## Test evidence

- `GET /health` returns `{"ok": true, "keys": 100}`.
- `GET /` returns 124,875 bytes and contains "Save to desktop".
- `POST /labels` with 100 nulls returns
  `{"ok":true,"saved":100,"unknown":0,"unlabeled":100}`.
- The test labels file was cleared after the round trip, so the operator starts
  clean.

## Label and score

1. Open the URL.
2. Label all 100. Use "Save to desktop" at the end, or at checkpoints.
3. `cd C:\Users\kcpat\projects\eyewright\bench\audit`
4. `python score_audit.py --markdown`
5. Put observed agreement and kappa in `bench/RIGOR.md`, and update `CLAIMS.md`
   C1 to backed or keep it partial with the bar.

## Restart

If the page returns 502, the Python server stopped. Restart it:

```powershell
cd C:\Users\kcpat\projects\eyewright\bench\audit
python serve_audit.py
```

The tailscale serve config persists. Check it with:

```powershell
& 'C:\Program Files\Tailscale\tailscale.exe' serve status
```

## Security

- Tailnet only, no public exposure.
- `key.jsonl` is not served; only `packet.html` and `/health`.
- POST is limited to 1 MB and to known keys.
- No auth beyond tailnet membership. Do not expose this page with a public
  funnel.
