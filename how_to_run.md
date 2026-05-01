I added a counselor-only API in [api.py](/home/lu/Thesis/CAMI/api.py) and a tiny dependency file at [requirements-api.txt](/home/lu/Thesis/CAMI/requirements-api.txt). It loads your `.env`, creates `CAMI` counselor sessions, and exposes chat endpoints.

The server is running here:

```text
http://127.0.0.1:8001
```

Health check:

```bash
curl http://127.0.0.1:8001/health
```

Create a counselor session:

```bash
curl -X POST http://127.0.0.1:8001/sessions \
  -H "Content-Type: application/json" \
  -d '{
    "goal": "reducing alcohol consumption",
    "behavior": "drinking alcohol",
    "model": "gpt-4o"
  }'
```

Then chat with that session:

```bash
curl -X POST http://127.0.0.1:8001/sessions/YOUR_SESSION_ID/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "I do not really think my drinking is a problem."
  }'
```

I also installed `fastapi`, `uvicorn`, and `python-dotenv` into your existing `cm-env` virtualenv. To restart the API later:

```bash
cm-env/bin/python -m uvicorn api:app --host 127.0.0.1 --port 8001
```

One note: this keeps sessions in memory, so restarting the server clears active conversations.

From the repo root:

```bash
cd /home/lu/Thesis/CAMI
source cm-env/bin/activate
cm-env/bin/python -m uvicorn api:app --host 127.0.0.1 --port 8001
```

Then test it in another terminal:

```bash
curl http://127.0.0.1:8001/health
```

You should see:

```json
{"status":"ok"}
```

If you want the interactive API docs, open:

```text
http://127.0.0.1:8001/docs
```

Make sure your `.env` has:

```bash
OPENAI_API_KEY=sk-your-key
```

No `OPENAI_BASE_URL` needed if you use OpenAI directly.