# CLAIMS

Claim ledger for eyewright. Kind, metric, baseline, evidence, status, next.
Status is backed, partial, or unbacked. A screening bench is labeled as such and
is not promoted to a confirmatory claim.

| id | claim | kind | metric | baseline | evidence | status | next |
|---|---|---|---|---|---|---|---|
| C1 | On the 600-decision noul bench, the local trio acts on 23.7% of decisions at 90.8% acted accuracy. | comparable | acted coverage, acted accuracy | single gate (main) | `docs/DEMO.md`, `docs/GATE-ANALYSIS.md` | partial | run the label audit and report kappa; freeze the protocol |
| C2 | `tev1:4b` matches published Jev 1.13.0 on calibration (Brier 0.049 vs 0.148) and trails it by 0.07 on accuracy. | comparable | Brier, KL, accuracy | published Jev 1.13.0 | `docs/RESULTS.md` (2026-10-04) | partial | pin model versions and rerun before quoting |
| C3 | The trio adds no decision value over the best single model on this benchmark. | comparable, negative | accuracy | `laya-typed-decisions` 0.766 | `docs/ENSEMBLE.md` | partial | same audit; keep the negative result |
| C4 | The 600-decision bench is a screening bench, not a confirmatory benchmark. | verifiable | n/a | n/a | `bench/RIGOR.md` | backed | the label audit closes the stated gap |

## Why these are partial

`bench/RIGOR.md` says the gold is teacher-generated, unaudited, and has no
inter-rater agreement. Until the label audit reports kappa, C1 to C3 are
screening claims. C4 is the honest label for the bench and is backed by the
rigor note itself.

## Next action

Label the 100-decision packet in `bench/audit/packet.html`, then run:

```powershell
python bench/audit/score_audit.py --markdown
```

If kappa is 0.61 or above, update C1 to backed with the number and date. If it
is below 0.61, C1 stays partial and the bench stays screening.
