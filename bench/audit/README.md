# Label audit

Bounds the label noise in the eyewright teacher gold. `bench/RIGOR.md` lists
"proxy labels, unaudited" as a known weakness; this is the audit that closes it.

## What it does

- Samples 100 cases, one decision each, 25 per workflow.
- Cycles the five question types within each workflow so the sample is not one
  question shape.
- Writes a blind packet. The gold labels are in `key.jsonl`, not in
  `packet.html`.
- Scores the human labels against the teacher gold with Cohen's kappa.

## Build

```powershell
cd C:\Users\kcpat\projects\eyewright\bench\audit
python build_packet.py
```

Outputs: `packet.html`, `packet.json`, `key.jsonl`.

## Label

Open `packet.html` in a browser. It is static; no server is needed.

- `1` to `4` records the option and advances.
- `Left` / `Right` moves without recording.
- `U` unmarks the current card.
- `Enter` skips without a label.
- `Download labels` writes `labels.json`.

Label all 100. An unlabeled decision is not a pass.

## Score

```powershell
python score_audit.py --markdown
```

The script refuses to score while any key is unlabeled.

## Reading the number

Kappa bands, from `verifier-agreement-audit`:

| kappa | reading | action |
|---|---|---|
| 0.81 to 1.00 | almost perfect | the gold can carry a confirmatory claim |
| 0.61 to 0.80 | substantial | usable; name the disagreement cells |
| 0.41 to 0.60 | moderate | the bench stays screening |
| 0.21 to 0.40 | fair | rewrite the gold |
| 0.00 to 0.20 | slight or poor | the gold is not measuring the thing |

Report observed agreement and kappa together. Name the confusion cells; a single
number is not a finding.

## Record

Put the result in `bench/RIGOR.md` under "Label audit" and update the status
line. If kappa is below 0.61, the bench stays screening and the result is a
failure with the bar, not a hidden number.
