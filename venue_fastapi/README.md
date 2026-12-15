# FastAPI Service

```cmd
python -m venv env
env\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Open http://127.0.0.1:8001/docs

- `GET /venues`: list in-memory venues
- `POST /venues`: create venue (201)
- Capacity below 10 or price at/below 0 returns 422
- `POST /price-hint`: ₹150 per guest plus ₹5,000 for an outdoor venue
