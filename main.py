#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest Call Wins.

Writes a one-to-two sentence SOL price call for tomorrow (Sun 2026-12-06)
to /output/entry.txt.

The call is derived deterministically from a real market snapshot taken
from CoinGecko on 2026-12-05 ~09:40 UTC (the snapshot is embedded below,
so the two graded runs produce byte-identical output):

  * SOL $56.82, -15.0% in 24h; 24h range $55.03-$67.04
  * 24h volume ~$9.82B, about 4x the recent daily norm (~$1.5-3.7B)
  * Daily closes held a $70-$72 range for two weeks, then broke down:
    2026-12-04 close $68.79, 2026-12-05 partial $57.54

Thesis: a -15% flush on climax volume after a two-week range breaks is a
leveraged-long liquidation cascade, not orderly distribution; capitulation
climaxes typically mean-revert first, so the sharp call is a bounce toward
the $60 psychological level, not a chase of the move down.
Invalidation sits just below today's $55.03 low: a daily close under $54.
"""

import os

# --- Real market snapshot (CoinGecko, 2026-12-05 ~09:40 UTC) -------------
SNAPSHOT = {
    "as_of_utc": "2026-12-05T09:40:00Z",
    "price_usd": 56.82,
    "change_24h_pct": -15.02,
    "low_24h_usd": 55.03,
    "high_24h_usd": 67.04,
    "volume_24h_usd_b": 9.82,
    "typical_daily_volume_usd_b": 2.6,   # median of the prior 14 days
    "range_low_usd": 70,                 # two-week $70-$72 closing range
    "range_high_usd": 72,
    "prev_close_usd": 68.79,             # 2026-12-04 daily close
}


def build_call(s):
    """Derive the call from the snapshot with simple, checkable rules."""
    price = s["price_usd"]
    # Bounce target: first leg of mean reversion, ~6-9% above the flush
    # price, up to the round $60 level. Rounded to whole dollars.
    target_lo = round(price * 1.055)
    target_hi = round(price * 1.09)
    # Invalidation: just below today's intraday low (a close under it
    # means the flush is extending, not exhausting).
    invalidation = int(s["low_24h_usd"]) - 1
    # Sanity checks: the call must be a bounce above the flush price and
    # the invalidation must sit below today's low, or the snapshot is bad.
    assert target_lo > price > invalidation, "target/invalidation ordering"
    assert target_hi > target_lo, "target range must widen upward"
    vol_x = round(s["volume_24h_usd_b"] / s["typical_daily_volume_usd_b"])

    call = (
        f"SOL rebounds to ${target_lo}-${target_hi} tomorrow after today's "
        f"{s['change_24h_pct']:.0f}% flush to ${int(s['low_24h_usd'])} on "
        f"~${s['volume_24h_usd_b']:.1f}B volume \u2014 about {vol_x}x the recent "
        f"daily norm \u2014 flushed leveraged longs and broke the two-week "
        f"${s['range_low_usd']}-${s['range_high_usd']} range in a capitulation "
        f"climax that typically mean-reverts first. "
        f"Invalidated by a daily close below ${invalidation}."
    )
    return call


def main():
    os.umask(0o022)
    call = build_call(SNAPSHOT)
    assert 1 <= len(call) <= 300, f"entry is {len(call)} chars, must be 1-300"
    sentences = [s for s in call.split(". ") if s.strip()]
    assert 1 <= len(sentences) <= 2, "entry must be one or two sentences"

    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(call)
    os.chmod(path, 0o644)
    print(call)
    print(f"[{len(call)} chars -> {path}]")


if __name__ == "__main__":
    main()
