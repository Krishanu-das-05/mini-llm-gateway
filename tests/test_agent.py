from pydantic import BaseModel
from app.agent import run_agent
from app.tools import Tool, ToolRegistry

class OrderArgs(BaseModel):
    order_id: str

def make_registry():
    registry = ToolRegistry()
    registry.register(Tool("status", "Order status", lambda order_id: "in transit", OrderArgs))
    return registry

def ask_for(order_id):
    return {"final": False, "name": "status", "args": {"order_id": order_id}}

def test_final_answer_is_returned():
    def model(messages):
        return {"final": True, "text": "done"}
    assert run_agent(model, make_registry(), []) == "done"

def test_tool_result_reaches_the_model():
    def model(messages):
        if messages and messages[-1]["role"] == "tool":
            return {"final": True, "text": messages[-1]["content"]["result"]}
        return ask_for("A12")
    assert run_agent(model, make_registry(), []) == "in transit"

def test_repeated_tool_call_stops():
    def model(messages):
        return ask_for("A12")
    assert run_agent(model, make_registry(), []) == "repeated tool call"

def test_stops_at_six_model_calls():
    seen = []
    def model(messages):
        seen.append(1)
        return ask_for(str(len(seen)))
    assert run_agent(model, make_registry(), []) == "call limit"
    assert len(seen) == 6