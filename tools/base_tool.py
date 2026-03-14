# tools/base_tool.py

class BaseTool:
    name = "base"

    def execute(self, user_input: str) -> dict:
        raise NotImplementedError