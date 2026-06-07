from pydantic import BaseModel
from transformers import pipeline

from app.chain.runnable import Runnable
from app.config import MAX_NEW_TOKENS, MODEL_NAME
from app.data import get_dataset

class PromptInput(BaseModel):
    question: str

class PromptOutput(BaseModel):
    prompt: str

class LLMOutput(BaseModel):
    raw_answer: str

class FinalAnswer(BaseModel):
    answer: str


class PromptBuilder(Runnable[PromptInput, PromptOutput]):
    def __init__(self):
        super().__init__(self.build_prompt)

    def build_prompt(self, value: PromptInput) -> PromptOutput:
        df = get_dataset()

        if df is None:
            stats = "No dataset has been uploaded."
            preview = ""
        else:
            preview = df.head(10).to_string(index=False)
            stats = df.describe(include="all").to_string()

        prompt = f"""
You are a data analyst.

Use only this dataset information. Do not invent values.

Dataset preview:
{preview}

Dataset statistics:
{stats}

Question:
{value.question}

Short answer:
"""
        return PromptOutput(prompt=prompt)


class LLMRunner(Runnable[PromptOutput, LLMOutput]):
    def __init__(self):
        super().__init__(self.run_llm)
        self.generator = pipeline(
            "text-generation",
            model=MODEL_NAME,
        )

    def run_llm(self, value: PromptOutput) -> LLMOutput:
        result = self.generator(
            value.prompt,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
        )

        generated_text = result[0]["generated_text"]
        answer = generated_text.replace(value.prompt, "").strip()

        return LLMOutput(raw_answer=answer)

class ResponseParser(Runnable[LLMOutput, FinalAnswer]):
    def __init__(self):
        super().__init__(self.parse)

    def parse(self, value: LLMOutput) -> FinalAnswer:
        return FinalAnswer(answer=value.raw_answer.strip())
