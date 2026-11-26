"""Send one request to every model the server serves.

    pip install -e clients/python
    python3 examples/prism/01_first_request.py --url http://127.0.0.1:30000
"""

import argparse

from prism_client import PrismClient

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://127.0.0.1:30000")
args = p.parse_args()

client = PrismClient(args.url)
client.wait_until_ready()
models = client.models()
print("models served:", models)

for model in models:
    # A model that is not on the GPU yet is loaded on demand: the first answer can take several seconds.
    out = client.generate(model, "The three primary colors are", max_new_tokens=24)
    print(f"\n[{model}] {out.latency_s:.2f} s, {out.prompt_tokens} prompt + {out.completion_tokens} new tokens, "
          f"finish={out.finish_reason}")
    print("   ", out.text.strip())
