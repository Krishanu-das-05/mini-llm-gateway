import pytest
from pydantic import BaseModel
from app.tools import Tool, ToolRegistry

class AddArgs(BaseModel):
    a: int
    b: int

def add(a, b):
    return a + b

def make_registry():
    registry = ToolRegistry()
    registry.register(Tool("add", "Add two numbers", add, AddArgs))
    return registry

def test_registered_tool_runs():
    registry = make_registry()
    assert registry.run("add", {"a": 2, "b": 3}) == {"ok": True, "result": 5}

def test_unknown_tool_returns_error():
    result = make_registry().run("missing", {})
    assert result["ok"] is False
    assert "missing" in result["error"]

def test_duplicate_name_raises():
    registry = make_registry()
    with pytest.raises(ValueError):
        registry.register(Tool("add", "Another add", add, AddArgs))

def test_bad_arguments_do_not_run_the_tool():
    calls = []
    registry = ToolRegistry()
    registry.register(Tool("add", "Add", lambda a, b: calls.append(1), AddArgs))
    result = registry.run("add", {"a": "two", "b": 3})
    assert result["ok"] is False
    assert calls == []

def test_crashing_tool_returns_error():
    def broken(a, b):
        raise RuntimeError("database is down")
    registry = ToolRegistry()
    registry.register(Tool("add", "Add", broken, AddArgs))
    result = registry.run("add", {"a": 1, "b": 2})
    assert result["ok"] is False
    assert "database is down" in result["error"]