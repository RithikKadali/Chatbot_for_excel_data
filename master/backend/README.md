## Backend — FastAPI + LangChain SQL Agent (Azure OpenAI)

### Setup (Windows / PowerShell)

```powershell
cd master\backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

Copy-Item .env.example .env
notepad .env          # paste your REGENERATED Azure OpenAI key

python ingest.py      # builds store/meetings.db from ..\..\meetings.xlsx
uvicorn app.main:app --reload --port 8000
```

Try:
- http://localhost:8000/docs
- `POST /chat`  body `{ "message": "How many meetings in March?" }`
