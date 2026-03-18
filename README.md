# VulnerableNotes

Заведомо уязвимое веб-приложение для ведения заметок, созданное для демонстрации распространенных уязвимостей в системе безопасности и того, как инструменты DevSecOps их выявляют.

## Быстрый старт

### Docker (рекомендуется)

```bash
# Build and run
docker compose up --build

# Open in browser
open http://localhost:8000
```

### Локально (Poetry)

```bash
# Install dependencies
poetry install

# Run the app
poetry run uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Open in browser
open http://localhost:8000
```

### Креды от админки

| Email | Password |
|---|---|
| `admin@notes.local` | `admin` |


---

## ⚖️ Disclaimer

This project is provided for **educational purposes only**. The authors are not responsible for any misuse. Always practice security testing ethically and only on systems you own or have permission to test.
