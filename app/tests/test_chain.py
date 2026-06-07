import pandas as pd

from app import data
from app.chain.steps import LLMOutput, PromptBuilder, PromptInput, ResponseParser


def setup_function():
    data.dataset = None


def test_prompt_builder_includes_question_and_dataset_stats():
    df = pd.DataFrame(
        {
            "city": ["Malmo", "Stockholm"],
            "temp_c": [8.3, 6.1],
        }
    )
    data.save_dataset(df)

    result = PromptBuilder().invoke(
        PromptInput(question="Vilken stad har hogst medeltemperatur?")
    )

    assert "Vilken stad har hogst medeltemperatur?" in result.prompt
    assert "Malmo" in result.prompt
    assert "temp_c" in result.prompt


def test_prompt_builder_handles_missing_dataset():
    result = PromptBuilder().invoke(PromptInput(question="Finns data?"))

    assert "No dataset has been uploaded." in result.prompt
    assert "Finns data?" in result.prompt


def test_response_parser_strips_whitespace():
    result = ResponseParser().invoke(LLMOutput(raw_answer="  Malmo har hogst temperatur.  "))

    assert result.answer == "Malmo har hogst temperatur."
