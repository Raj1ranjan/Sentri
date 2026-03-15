class FileTool:

    def __init__(self, file_agent):
        self.file_agent = file_agent

    def execute(self, user_input: str):

        words = user_input.split()
        filename = words[-1]

        results = self.file_agent.search_file(filename)

        if results:

            reply = "📂 I found these files, sir:\n\n"

            for r in results[:10]:
                reply += f"• {r}\n"

            return reply

        return f"I'm sorry, sir. I couldn't find anything matching '{filename}'."

    def run(self, user_input: str):
        return self.execute(user_input)