# KEERAWI BINGO API

Shared state so the Telegram bot and Web App stay in sync.

## Endpoints
| Method | Path | Auth | Use |
|--------|------|------|-----|
| GET | `/api/state` | no | Web App poll |
| POST | `/api/call` | secret | Bot: number called |
| POST | `/api/start` | secret | Bot: round start |
| POST | `/api/buy` | secret | Bot: card sold |
| POST | `/api/reset` | secret | Bot: free all |
| POST | `/api/end` | secret | Bot: round end |

Header: `X-API-Key: your_secret`

## Deploy on Render (free)
1. Push this folder to a GitHub repo
2. Render → New Web Service → connect repo
3. Build: `pip install -r requirements.txt`
4. Start: `uvicorn main:app --host 0.0.0.0 --port $PORT`
5. Env: `API_SECRET=long-random-string`
6. Copy URL e.g. `https://keerawi-bingo-api.onrender.com`

## Local test
```bash
pip install -r requirements.txt
export API_SECRET=testsecret
uvicorn main:app --reload --port 8000
```

Open http://127.0.0.1:8000/docs
