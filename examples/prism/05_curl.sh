#!/usr/bin/env bash
# The raw HTTP API with curl (any language that can POST JSON works the same way).
URL=${1:-http://127.0.0.1:30000}

echo "--- is the server up?"
curl -s -o /dev/null -w "%{http_code}\n" "$URL/health"

echo "--- which models does it serve?"
curl -s "$URL/get_model_names"; echo

MODEL=$(curl -s "$URL/get_model_names" | python3 -c "import json,sys;print(json.load(sys.stdin)[0])")

echo "--- one completion from $MODEL"
curl -s "$URL/generate" -H "Content-Type: application/json" -d '{
  "model": "'"$MODEL"'",
  "text": "The capital of Italy is",
  "sampling_params": {"max_new_tokens": 16, "temperature": 0}
}'; echo

echo "--- streaming (Server-Sent Events: each data: line holds the whole text so far)"
curl -sN "$URL/generate" -H "Content-Type: application/json" -d '{
  "model": "'"$MODEL"'",
  "text": "Count from one to five:",
  "sampling_params": {"max_new_tokens": 24, "temperature": 0},
  "stream": true
}'; echo

echo "--- an unknown model is rejected with HTTP 400"
curl -s -w "\nHTTP %{http_code}\n" "$URL/generate" -H "Content-Type: application/json" \
  -d '{"model": "no-such-model", "text": "hi"}'
