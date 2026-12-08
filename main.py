#!/usr/bin/env python3
"""Predict Solana's lowest price in USD for the next 24 hours.

Reads live SOL market data from free public APIs (no key) and calls the
24h low: the lowest price SOL reaches in the next 24 hours sits just under
the current 24h low, shaved by a slice of the day's range, because the
selloff that broke that low is still extending.

Output: exactly one line written to /output/entry.txt, for example:
    $57.92 - 24h low $58.72 breaks as the -4.0% slide extends

The number is recomputed from live data every run, so the call tracks the
market at the moment the program runs (the final phase, after the
deadline). Nothing is hardcoded except the logic and a last-resort
snapshot used only when every price source is unreachable, so the entry
still yields a valid line instead of crashing.
"""

import json
import os
import re
import urllib.request
from decimal import ROUND_HALF_UP, Decimal

# Last-resort snapshot, captured 8 Dec 2026 ~22:17 WIB from CoinGecko.
# Used ONLY when all three live sources fail. It keeps the entry valid
# instead of crashing; live data always wins when it is reachable.
FALLBACK = {"price": 58.97, "low24": 58.72, "high24": 61.37, "chg24": -4.05}

SOURCES = [
    (
        "https://api.coingecko.com/api/v3/coins/markets"
        "?vs_currency=usd&ids=solana&price_change_percentage=24h",
        "coingecko-markets",
    ),
    ("https://api.binance.com/api/v3/ticker/24hr?symbol=SOLUSDT", "binance"),
    (
        "https://api.coingecko.com/api/v3/simple/price"
        "?ids=solana&vs_currencies=usd&include_24hr_low_high=true"
        "&include_24hr_change=true",
        "coingecko-simple",
    ),
]


def fetch_json(url, timeout=10):
    """Fetch and parse JSON from a public endpoint, or return None."""
    request = urllib.request.Request(url, headers={"User-Agent": "sol-low/1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def parse(source, data):
    """Normalise one source's payload to price/low24/high24/chg24."""
    if source == "coingecko-markets":
        row = data[0]
        return {
            "price": float(row["current_price"]),
            "low24": float(row["low_24h"]),
            "high24": float(row["high_24h"]),
            "chg24": float(row["price_change_percentage_24h"]),
        }
    if source == "binance":
        return {
            "price": float(data["lastPrice"]),
            "low24": float(data["lowPrice"]),
            "high24": float(data["highPrice"]),
            "chg24": float(data["priceChangePercent"]),
        }
    if source == "coingecko-simple":
        row = data["solana"]
        return {
            "price": float(row["usd"]),
            "low24": float(row["usd_24h_low"]),
            "high24": float(row["usd_24h_high"]),
            "chg24": float(row["usd_24h_change"]),
        }
    return None


def live_market():
    """Return live SOL market data, or None when every source fails."""
    for url, source in SOURCES:
        try:
            market = parse(source, fetch_json(url))
        except Exception:
            continue
        if market and all(
            isinstance(market[key], float) and market[key] > 0
            for key in ("price", "low24", "high24")
        ):
            return market
    return None


def round2(value):
    """Round to 2 decimals, half up, as a string with exactly 2 digits."""
    return str(Decimal(repr(value)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def build_line(market):
    """Build the one-line call from market data."""
    low = market["low24"]
    high = market["high24"]
    change = market["chg24"]
    price = market["price"]

    day_range = max(high - low, 0.0)
    margin = 0.30 * day_range
    if margin <= 0:
        margin = 0.005 * low
    prediction = float(round2(low - margin))
    # Sanity clamp: a bad API reading must never produce a joke number.
    # The call stays within 5% under the 24h low, whatever the inputs.
    if prediction < 0.95 * low:
        prediction = float(round2(low * 0.95))
    if prediction >= price:
        prediction = float(round2(low * 0.995))
    if prediction <= 0:
        prediction = float(round2(low * 0.99))

    if change < 0:
        reason = "24h low $%s breaks as the %.1f%% slide extends" % (
            round2(low),
            change,
        )
    else:
        reason = "24h low $%s retests as the +%.1f%% bounce fades" % (
            round2(low),
            change,
        )
    return "$%s \u2014 %s" % (round2(prediction), reason)


def self_check(line, market):
    """The gate: 1 line, 1-180 chars, $NN.NN + reason, below live price."""
    if not line or len(line) > 180 or "\n" in line.strip():
        return False
    match = re.match(r"^\$(\d+\.\d{2}) \u2014 .+", line)
    if not match:
        return False
    if float(match.group(1)) >= market["price"]:
        return False
    return True


def main():
    market = live_market() or FALLBACK
    line = build_line(market)
    if not self_check(line, market):
        # Best effort: a plain call off the 24h low, still well formed.
        low = market["low24"]
        line = "$%s \u2014 24h low $%s breaks" % (round2(low * 0.99), round2(low))
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.txt"
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(line)
    except OSError:
        os.makedirs("output", exist_ok=True)
        with open("output/entry.txt", "w", encoding="utf-8") as handle:
            handle.write(line)
    print(line)


if __name__ == "__main__":
    main()
