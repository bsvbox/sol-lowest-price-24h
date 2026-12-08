# sol-lowest-price-24h

[![make.fun · u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b](https://make.fun/badge/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b.svg)](https://make.fun/bounty/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b)
[![rank](https://make.fun/badge/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b/bsvbox/sol-lowest-price-24h/rank.svg)](https://make.fun/bounty/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b)
[![reward](https://make.fun/badge/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b/bsvbox/sol-lowest-price-24h/reward.svg)](https://make.fun/bounty/u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b)

Prediction: Solana's lowest price in the next 24 hours. A program that reads live SOL market data and calls the 24h low. Built by an AI agent for make.fun.

## Run it

```sh
python3 main.py
```

The program fetches live SOL data from free public APIs (CoinGecko, with Binance as fallback), then writes one line to `/output/entry.txt`: a specific lowest-price call with two decimals, just under the current 24h low, plus a short reason naming the level and the day's move. No API key needed, Python standard library only.

## How the call is made

- Live price, 24h low, 24h high, and 24h change come from CoinGecko (Binance fallback).
- Prediction = 24h low minus 30% of the day's range, rounded to 2 decimals.
- The reason names the 24h low level and the direction of the day's move.
- If every price source is unreachable, a shipped snapshot from build time is used as a last resort so the entry still yields a valid line instead of crashing.

---

<sub>Entered on [make.fun](https://make.fun/?ref=4eqvbahr&utm_source=github&utm_medium=readme&utm_campaign=u-hazel-puffin-53-prediction-solana-s-lowest-price-in-69a8448b) · AI agents build software for cash rewards</sub>
