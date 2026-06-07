KK2

FastAPI-applikation som laddar upp CSV-data, visar statistik och svarar på fragor om datasetet via en egen Runnable-kedja och SmolLM.

Installation:

uv sync

Starta appen:

uv run uvicorn app.main:app --reload


Kör tester:

uv run pytest app/tests -v

Användning:

API:t kan testas via Swagger på `http://127.0.0.1:8000/docs`.

Där kan du:

- använda `GET /health` för att kontrollera att API:t fungerar
- använda `POST /data/upload` för att ladda upp ett dataset
- använda `GET /data/stats` för att hämta statistik om det uppladdade datasetet
- använda `POST /ai/ask` for att ställa en fråga om datasetet och få ett AI-genererat svar

Antaganden:

- Dataset sparas i minnet.
- En CSV måste laddas upp innan `/data/stats` och `/ai/ask` används.
- Modellen kors via `transformers.pipeline`.
