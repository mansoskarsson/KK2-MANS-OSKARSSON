from app.chain.runnable import Runnable


class PromptBuilder(Runnable[str, str]):
    def __init__(self):
        super().__init__(self.build_prompt)

    def build_prompt(self, question: str) -> str:
        return f"Give a short answer to the question: {question}"


class LLMRunner(Runnable[str, str]):
    def __init__(self):
        super().__init__(self.run_llm)

    def run_llm(self, prompt: str) -> str:
        return f"Mock LLM answer based on the prompt: {prompt}"


class ResponseParser(Runnable[str, str]):
    def __init__(self):
        super().__init__(self.parse)

    def parse(self, raw_response: str) -> str:
        return raw_response.strip()