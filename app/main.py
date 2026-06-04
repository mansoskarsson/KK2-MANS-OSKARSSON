from fastapi import FastAPI, UploadFile, File, HTTPException
import pandas as pd
from app.data import save_dataset, get_dataset
from pydantic import BaseModel
from app.chain.pipeline import ask_chain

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
    answer = ask_chain.invoke(request.question)
    return {"answer": answer}