# CareLine

CareLine is a queue management app for a clinic laboratory. Patients join a queue for urinalysis, a blood test or vaccinations from their phone, see their ticket number, status and position, and lab staff call, serve or mark no-shows from a dashboard. Senior citizens, PWDs, pregnant patients and sick children can use the priority lane and are called first.

Requirements: see [docs/requirements.md](docs/requirements.md). 

## Run it

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
flask --app app run --debug
```

Open http://127.0.0.1:5000.

## Notes

- Tickets live in a Python list, so they disappear when the server restarts. Week 4 moves them to PostgreSQL.
- The staff dashboard is open to everyone for now. Staff login comes in a later week.
