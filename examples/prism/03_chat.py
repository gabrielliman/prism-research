"""Chat with an instruct model. The server takes raw text, so the client applies the model's chat template
(needs `pip install transformers`). `tokenizer` is the model_path of that model in the server config.

    python3 examples/prism/03_chat.py --model qwen-1.5b --tokenizer Qwen/Qwen2.5-1.5B-Instruct
"""

import argparse

from prism_client import PrismClient

p = argparse.ArgumentParser()
p.add_argument("--url", default="http://127.0.0.1:30000")
p.add_argument("--model", default="qwen-1.5b")
p.add_argument("--tokenizer", default="Qwen/Qwen2.5-1.5B-Instruct")
args = p.parse_args()

client = PrismClient(args.url)
messages = [{"role": "system", "content": "You are a concise assistant."},
            {"role": "user", "content": "Give me three tips for writing clear documentation."}]
out = client.chat(args.model, messages, tokenizer=args.tokenizer, max_new_tokens=200,
                  slo=2.0)  # optional: "I want the first token within 2 s" (used by deadline policies)
print(out.text)

# Multi-turn: append the answer and ask again
messages += [{"role": "assistant", "content": out.text}, {"role": "user", "content": "Now in one sentence."}]
print("\n---\n" + client.chat(args.model, messages, tokenizer=args.tokenizer, max_new_tokens=60).text)
