"""Send many concurrent requests to several models (open loop, Poisson arrivals) and print per-model latency.
This is the typical way another program uses Prism: one async client, many requests in flight, each naming
its model. Prism loads/unloads models as demand moves between them.

    pip install -e "clients/python[async]"
    python3 examples/prism/04_concurrent_load.py --rate 4 --duration 60
"""

import argparse
import asyncio
import random
import statistics
import time
from collections import defaultdict

from prism_client import AsyncPrismClient, PrismError

PROMPTS = ["Summarize the plot of a heist movie in three sentences.",
           "List five uses of a paperclip.",
           "Explain what a hash table is to a beginner.",
           "Write a short product description for a reusable water bottle."]


async def one(client, model, prompt, max_new_tokens, slo, stats):
    t0 = time.perf_counter()
    try:
        out = await client.generate(model, prompt, max_new_tokens=max_new_tokens, temperature=0.7, slo=slo)
        stats[model]["lat"].append(out.latency_s)
        stats[model]["tok"] += out.completion_tokens or 0
    except (PrismError, asyncio.TimeoutError) as e:
        stats[model]["err"] += 1
        print(f"[{model}] failed after {time.perf_counter() - t0:.1f} s: {e}")


async def main(a):
    async with AsyncPrismClient(a.url) as client:
        models = a.models or await client.models()
        weights = [1.0 / (i + 1) for i in range(len(models))]  # skewed popularity: model 1 busiest
        stats = defaultdict(lambda: {"lat": [], "tok": 0, "err": 0})
        tasks, end = [], time.time() + a.duration
        print(f"sending ~{a.rate} req/s for {a.duration} s to {models}")
        while time.time() < end:
            model = random.choices(models, weights)[0]
            tasks.append(asyncio.create_task(one(client, model, random.choice(PROMPTS), a.max_new_tokens, a.slo, stats)))
            await asyncio.sleep(random.expovariate(a.rate))
        await asyncio.gather(*tasks)

    print(f"\n{'model':<16}{'done':>6}{'err':>5}{'p50 s':>8}{'p90 s':>8}{'tokens':>8}")
    for m in models:
        s = stats[m]
        lat = sorted(s["lat"])
        p = (lambda q: lat[min(len(lat) - 1, int(q * len(lat)))]) if lat else (lambda q: float("nan"))
        print(f"{m:<16}{len(lat):>6}{s['err']:>5}{statistics.median(lat) if lat else float('nan'):>8.2f}"
              f"{p(0.9):>8.2f}{s['tok']:>8}")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://127.0.0.1:30000")
    p.add_argument("--models", nargs="*", help="default: every model the server serves")
    p.add_argument("--rate", type=float, default=4.0, help="requests per second, all models together")
    p.add_argument("--duration", type=float, default=60.0)
    p.add_argument("--max-new-tokens", type=int, default=128)
    p.add_argument("--slo", type=float, default=None, help="seconds to first token (deadline policies use it)")
    asyncio.run(main(p.parse_args()))
