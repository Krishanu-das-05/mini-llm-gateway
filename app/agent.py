import json
import time

MAX_MODEL_CALLS = 6
TURN_BUDGET_S = 30

def run_agent(model, registry, messages):
    start = time.monotonic()
    calls = 0
    seen = set()
    messages = list(messages)

    while True:
        if time.monotonic() - start >= TURN_BUDGET_S:
            return "time limit"
        if calls >= MAX_MODEL_CALLS:
            return "call limit"

        result = model(messages)
        calls += 1
        if result["final"]:
            return result["text"]

        key = (result["name"], json.dumps(result["args"], sort_keys=True))
        if key in seen:
            return "repeated tool call"
        seen.add(key)

        output = registry.run(result["name"], result["args"])
        messages.append({"role": "assistant", "name": result["name"], "args": result["args"]})
        messages.append({"role": "tool", "content": output})