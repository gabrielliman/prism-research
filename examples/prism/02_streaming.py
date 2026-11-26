"""Stream tokens as they are generated.

    python3 examples/prism/02_streaming.py --url http://127.0.0.1:30000 --model qwen-0.5b
"""

import argparse

from prism_client import PrismClient

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://127.0.0.1:30000")
p.add_argument("--model", help="model_name from the server config (default: the first one)")
args = p.parse_args()

client = PrismClient(args.url)
model = args.model or client.models()[0]

final = []  # generate_stream appends the final GenerateResult here
for piece in client.generate_stream(model, "Explain in two sentences why GPUs are good at matrix math.",
                                    max_new_tokens=96, temperature=0.7, result=final):
    print(piece, end="", flush=True)
r = final[0]
print(f"\n\n[{model}] first token after {r.ttft_s:.2f} s, done after {r.latency_s:.2f} s, "
      f"{r.completion_tokens} tokens")
