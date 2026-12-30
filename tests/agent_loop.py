"""A simple agent loop, end to end, with stub helpers so it runs.

Rules:
  - at most 6 model calls and 30 seconds per turn
  - the same tool with the same arguments twice stops the turn
  - a tool that fails or is slow returns an error result to the model
  - every path sends exactly one message
"""
import json
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as ToolTimeout
from dataclasses import dataclass

MAX_MODEL_CALLS = 6
TURN_BUDGET_S = 30.0
TOOL_TIMEOUT_S = 8.0
SAFE_NOTE = "Thanks for your patience. A member of our team will review this and get back to you."
SAFE_NOTE_UNQUEUED = "We could not reach our review team. Please contact support directly."

_pool = ThreadPoolExecutor(max_workers=4)


@dataclass
class ModelResult:
    is_final: bool
    text: str = ""
    name: str = ""
    args: dict = None


# ---- helpers (stubs: replace with the real ones) ----
def ask_model(messages):
    raise NotImplementedError


def run_tool(name, args):
    raise NotImplementedError


def send(text):
    print("SEND:", text)


def queue_for_human(case, reason):
    print("QUEUE:", case, "|", reason)


# ---- the loop ----
def run_tool_safely(name, args):
    """Never raises. A failure or a timeout becomes an error result for the model."""
    future = _pool.submit(run_tool, name, args)
    try:
        return future.result(timeout=TOOL_TIMEOUT_S)
    except ToolTimeout:
        # The thread keeps running. A write tool must carry an idempotency key.
        return {"error": f"{name} timed out after {TOOL_TIMEOUT_S:.0f}s"}
    except Exception as exc:
        return {"error": f"{name} failed: {exc}"}


def handle_turn(case, messages):
    start = time.monotonic()
    messages = list(messages)
    calls = 0
    seen = set()
    reply = None
    reason = None

    while True:
        # Piece 1: limits are checked at the top of every pass, before the model call.
        if time.monotonic() - start >= TURN_BUDGET_S:
            reason = f"time limit reached ({TURN_BUDGET_S:.0f}s) after {calls} model call(s)"
            break
        if calls >= MAX_MODEL_CALLS:
            reason = f"model call limit reached ({MAX_MODEL_CALLS})"
            break

        # Piece 2: ask the model and count the call.
        result = ask_model(messages)
        calls += 1
        if result.is_final:
            reply = result.text
            break

        # Piece 4: the same tool with the same arguments twice means it is looping.
        key = (result.name, json.dumps(result.args, sort_keys=True))
        if key in seen:
            reason = f"same tool call repeated: {result.name}"
            break
        seen.add(key)

        # Piece 3: run the tool and feed the result (or error) back to the model.
        tool_result = run_tool_safely(result.name, result.args)
        messages.append({"role": "assistant", "tool_call": {"name": result.name, "args": result.args}})
        messages.append({"role": "tool", "name": result.name, "content": tool_result})

    # Piece 5: exactly one message on every path.
    if reply is not None:
        send(reply)
    else:
        try:
            queue_for_human(case, reason)
            send(SAFE_NOTE)
        except Exception:
            send(SAFE_NOTE_UNQUEUED)


# ---- demo with a scripted model ----
def _demo(script, tools):
    steps = iter(script)
    globals()["ask_model"] = lambda messages: next(steps)
    globals()["run_tool"] = lambda name, args: tools[name](**args)
    handle_turn("case-1", [{"role": "user", "content": "service is slow"}])


if __name__ == "__main__":
    print("1. normal: one tool, then a final answer")
    _demo([ModelResult(False, name="get_logs", args={"service": "api"}),
           ModelResult(True, text="The api service is out of connections.")],
          {"get_logs": lambda service: {"lines": 120}})

    print("2. loop: same tool twice")
    _demo([ModelResult(False, name="get_logs", args={"service": "api"}),
           ModelResult(False, name="get_logs", args={"service": "api"})],
          {"get_logs": lambda service: {"lines": 120}})

    print("3. tool error is returned to the model, which then answers")
    def broken(service): raise RuntimeError("metrics backend down")
    _demo([ModelResult(False, name="get_metrics", args={"service": "api"}),
           ModelResult(True, text="Metrics are unavailable; logs show errors.")],
          {"get_metrics": broken})

    print("4. call limit: the model never gives a final answer")
    _demo([ModelResult(False, name="get_logs", args={"n": i}) for i in range(10)],
          {"get_logs": lambda n: {"n": n}})