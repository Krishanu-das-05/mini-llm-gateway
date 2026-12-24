from pydantic import ValidationError

class Tool:
    def __init__(self, name, description, function, args_model):
        self.name = name
        self.description = description
        self.function = function
        self.args_model = args_model

class ToolRegistry:
    def __init__(self):
        self.tools = {}

    def register(self, tool: Tool):
        if tool.name in self.tools:
            raise ValueError(f"Tool {tool.name} already exists")
        self.tools[tool.name] = tool

    def run(self, name: str, args: dict):
        tool = self.tools.get(name)
        if not tool:
            return {"ok": False, "error": f"Tool {name} not found"}

        try:                                    
            checked = tool.args_model(**args)
        except ValidationError as error:
            return {"ok": False, "error": f"Bad arguments: {error}"}

        try:                                  
            result = tool.function(**checked.model_dump())
        except Exception as error:
            return {"ok": False, "error": f"Tool {name} failed: {error}"}

        return {"ok": True, "result": result}