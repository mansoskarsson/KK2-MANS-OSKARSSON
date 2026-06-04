import pandas as pd

dataset: pd.DataFrame | None = None


def save_dataset(df: pd.DataFrame) -> None:
    global dataset
    dataset = df


def get_dataset() -> pd.DataFrame | None:
    return dataset