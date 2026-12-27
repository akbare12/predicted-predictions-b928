# Single Thesis Capital

[![make.fun bounty](badge.svg)](https://make.fun/bounty/predicted-predictions-week-01)

A single high-conviction prediction-market bot for predicted.gg,
entered in make.fun Predicted Predictions Week 01.

## Thesis

Sheikh Hasina does not return to Bangladesh by December 31 (NO,
around 0.735). The original first-choice contract was delisted by
the venue (close-only, verified live), so the bot moved to the
nearest listed single thesis in the same conviction band, resolving
inside the race window. One thesis, sized deliberately, instead of
a spray of small unrelated bets.

## Execution

- Deploy roughly 10% of equity, never chasing above a 0.76 ask.
- Maker ladder at 0.72 / 0.73 / 0.74 in many small tranches.
- Batches are spaced over a minute apart to respect the venue's
  per-minute volume cap.
- Every order is tagged `mf1.<commit8>.<n>` with a monotonic counter
  persisted in `bot-state.json` (gitignored).

## Risk

The position is fully cash-paid binary exposure: the most it can lose
is what was paid for it, and sizing at a tenth of equity keeps a
single wrong thesis from ruining the week. Resting maker orders at
0.72 / 0.73 only fill if the market comes to us.

## Files

- `bot.py` — live trading bot (stdlib only, curl transport).
- `main.py` — sandbox entrypoint copying `PREDICTED.json` to output.
- `PREDICTED.json` — bind-by-receipt for the predicted.gg agent.

Run live with `COMMIT8=<commit8> python3 bot.py <secret.json>`; the
secret file stays outside the repository and is never committed.
