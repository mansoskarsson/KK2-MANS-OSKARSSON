from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
from app.data import save_dataset, get_dataset
from pydantic import BaseModel
from app.chain.pipeline import ask_chain
from app.chain.steps import PromptInput

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/data/upload")
async def upload_data(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="File must be a CSV")

    try:
        df = pd.read_csv(file.file)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read CSV file")

    save_dataset(df)
    print("UPLOADED DATASET SHAPE:", df.shape)
    return {
        "rows": len(df),
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
    }


@app.get("/data/stats")
def data_stats():
    df = get_dataset()
    print("STATS DATASET IS:", None if df is None else df.shape)

    if df is None:
        raise HTTPException(status_code=404, detail="No dataset uploaded")

    return df.describe().to_dict()



class QuestionRequest(BaseModel):
    question: str


@app.post("/ai/ask")
def ask_ai(request: QuestionRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")

    if get_dataset() is None:
        raise HTTPException(
            status_code=404,
            detail="No dataset uploaded. Upload a CSV before asking questions.",
        )
    
    try:
        result = ask_chain.invoke(PromptInput(question=request.question))
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Model failed to generate answer: {exc}",
        ) from exc
    return {
        "question": request.question,
        "answer": result.answer,
        "model": "HuggingFaceTB/SmolLM2-135M-Instruct",
    }