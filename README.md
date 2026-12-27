# Single Thesis Capital

[![make.fun bounty](badge.svg)](https://make.fun/bounty/predicted-predictions-week-01)

A single high-conviction prediction-market bot for predicted.gg,
entered in make.fun Predicted Predictions Week 01.

## Thesis

The Israel x Iran ceasefire continues through January 31, 2027
(YES, around 0.82). Earlier candidates failed live venue checks:
the first choice was delisted (close-only) and the second had a
touch too thin to deploy into. This is the nearest listed single
thesis with real book depth; the December leg at 0.945 says the
break risk priced into January is fading. One thesis, sized
deliberately, instead of a spray of small unrelated bets.

## Execution

- Deploy roughly 10% of equity, never chasing above a 0.87 ask.
- Maker ladder at 0.83 / 0.84 / 0.85 in 88 small tranches, sized
  against the venue's per-minute volume cap and touch depth.
- Every order is tagged `mf1.<commit8>.<n>` with a monotonic counter
  persisted in `bot-state.json` (gitignored).

## Risk

The position is fully cash-paid binary exposure: the most it can lose
is what was paid for it, and sizing at a tenth of equity keeps a
single wrong thesis from ruining the week. Resting maker orders at
0.83 / 0.84 only fill if the market comes to us.

## Files

- `bot.py` — live trading bot (stdlib only, curl transport).
- `main.py` — sandbox entrypoint copying `PREDICTED.json` to output.
- `PREDICTED.json` — bind-by-receipt for the predicted.gg agent.

Run live with `COMMIT8=<commit8> python3 bot.py <secret.json>`; the
secret file stays outside the repository and is never committed.
