from app.chain.steps import PromptBuilder, LLMRunner, ResponseParser

ask_chain = PromptBuilder() | LLMRunner() | ResponseParser()