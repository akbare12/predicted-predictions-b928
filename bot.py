#!/usr/bin/env python3
"""Single Thesis Capital: one high-conviction prediction position.

Thesis: the Israel x Iran ceasefire continues through Jan 31, 2027
(YES, around 0.82). Earlier candidates failed live venue checks:
the first choice was delisted (close-only) and the second had a
touch too thin to deploy into (57 shares filled of 13,900 ordered).
This contract is the nearest listed single thesis with real depth
(ask book over 500k shares): the Dec 31 leg trades 0.945 and the
Feb 28 leg 0.745, so Jan 31 at 0.82 prices a break risk the
surviving December leg says is fading. We deploy roughly a tenth
of equity through a maker ladder at 0.83 / 0.84 / 0.85 in many
small tranches instead of one block.
"""
import json
import os
import subprocess
import sys
import time

API = "https://api.predicted.gg"
GAMMA = "https://gamma-api.polymarket.com/public-search?q=Israel%20Iran%20ceasefire%20January%2031%202027"
SYMBOL = "ISRAEL_X_IRAN_CEASEFIRE_CONTINUES_THROUG_BF9688CC_YES.POLYMARKET"
QUESTION = "Israel x Iran ceasefire continues through January 31, 2027?"
BUDGET_FRACTION = 0.10
MAX_ASK = 0.87
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bot-state.json")


def curl_json(url, key=None, payload=None):
    """HTTP JSON via curl with retries; amounts stay decimal strings."""
    last = None
    for attempt in range(5):
        cmd = ["curl", "-sS", "--max-time", "30", url]
        if key:
            cmd += ["-H", f"Authorization: Bearer {key}"]
        if payload is not None:
            cmd += ["-X", "POST", "-H", "Content-Type: application/json",
                    "-d", json.dumps(payload)]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        try:
            data = json.loads(proc.stdout)
            if proc.returncode == 0 and isinstance(data, dict):
                # Venue errors carry a code; only rate limits are retryable.
                if data.get("code") and data["code"] not in ("rate_limited",):
                    raise RuntimeError(f"venue error {url}: {data}")
                return data
            last = data
        except (ValueError, TypeError):
            last = proc.stderr.strip() or proc.stdout[:200]
        time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"request failed {url}: {last}")


def live_quote():
    """Verify the contract price on Gamma before committing capital."""
    data = curl_json(GAMMA)
    for event in data.get("events", []):
        for market in event.get("markets", []):
            if market.get("question") == QUESTION:
                prices = json.loads(market["outcomePrices"])
                return {
                    "yes": float(prices[0]),
                    "bid": float(market["bestBid"]),
                    "ask": float(market["bestAsk"]),
                }
    raise RuntimeError("market not found on Gamma")


def ladder_plan(budget):
    """88 small tranches: 0.85 cross, 0.84 / 0.83 maker rungs."""
    plan = []
    scale = budget / 10000.0
    for i in range(64):
        plan.append((0.85, max(5, round((128 + (i % 9) * 4) * scale))))
    for i in range(12):
        plan.append((0.84, max(5, round((118 + i * 3) * scale))))
    for i in range(12):
        plan.append((0.83, max(5, round((112 + i * 3) * scale))))
    return plan


def load_state():
    if os.path.exists(STATE):
        with open(STATE) as fh:
            return json.load(fh)
    return {"next_n": 1, "orders": []}


def save_state(state):
    with open(STATE, "w") as fh:
        json.dump(state, fh, indent=1)


def main():
    commit8 = os.environ.get("COMMIT8") or (sys.argv[1] if len(sys.argv) > 1 else "")
    if len(commit8) != 8:
        raise SystemExit("usage: COMMIT8=<commit8> bot.py <secret.json>")
    secret_path = sys.argv[2] if len(sys.argv) > 2 else os.environ["PREDICTED_SECRET"]
    with open(secret_path) as fh:
        key = json.load(fh)["api_key"]

    quote = live_quote()
    print("gamma quote", quote, flush=True)
    if quote["ask"] > MAX_ASK:
        raise SystemExit(f"ask {quote['ask']} above cap {MAX_ASK}; not chasing")

    account = curl_json(f"{API}/v1/account", key)
    equity = float(account["equity"])
    budget = equity * BUDGET_FRACTION
    print(f"equity {equity:.2f} budget {budget:.2f}", flush=True)

    plan = ladder_plan(budget)
    batches = [plan[i:i + 22] for i in range(0, len(plan), 22)]
    state = load_state()
    for batch_no, batch in enumerate(batches):
        if batch_no:
            print("pausing between batches", flush=True)
            time.sleep(5)
        for price, qty in batch:
            n = state["next_n"]
            client_id = f"mf1.{commit8}.{n}"
            order = curl_json(f"{API}/v1/orders", key, {
                "client_order_id": client_id,
                "symbol": SYMBOL,
                "asset_class": "prediction",
                "side": "buy",
                "qty": str(qty),
                "type": "limit",
                "limit_price": f"{price:.2f}",
                "time_in_force": "gtc",
            })
            state["next_n"] = n + 1
            state["orders"].append({"n": n, "client_order_id": client_id,
                                    "price": price, "qty": qty,
                                    "response": order})
            save_state(state)
            print(client_id, price, qty, json.dumps(order)[:300], flush=True)

    account = curl_json(f"{API}/v1/account", key)
    print("final account equity", account.get("equity"),
          "cash", account.get("cash"),
          "unrealized", account.get("unrealized_pnl"), flush=True)
    positions = curl_json(f"{API}/v1/positions", key)
    print("positions", json.dumps(positions)[:1000], flush=True)


if __name__ == "__main__":
    main()
