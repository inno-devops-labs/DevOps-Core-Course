# Lab 01 — DevOps Info Service

## 1. Framework Selection

I chose **Flask 3.1** because the service is small and only needs a few endpoints.
Flask is lightweight, has few dependencies and is easy to learn, so I can focus on
the DevOps parts of the course (Docker, CI, testing) instead of the framework.
FastAPI would give automatic OpenAPI docs and native async, but this app does not
need heavy async I/O. Django is too big for a single small service.

| Criterion      | Flask 3.1                        | FastAPI 0.136                      | Django 5.2                          |
|----------------|----------------------------------|------------------------------------|-------------------------------------|
| Footprint      | Small, few dependencies          | Small–medium (Starlette, Pydantic) | Large, "batteries included"         |
| Async support  | Async views possible, WSGI-based | Native async (ASGI)                | Partial (async views, ASGI)         |
| OpenAPI/docs   | Not built in (needs extensions)  | Built in, auto `/docs` (Swagger)   | Not built in (DRF + extra packages) |
| Learning curve | Easy                             | Easy–medium (type hints)           | Steep                               |

## 2. Best Practices Applied

- **Pinned dependency (`Flask==3.1.3`)** — every machine (mine, CI, Docker) installs exactly the same version, so behaviour is reproducible.
- **Virtual environment (`venv`)** — project dependencies are isolated from the system Python and from other projects.
- **`.gitignore`** — caches, `venv/`, logs and IDE/OS files stay out of the repository because they are machine-specific or auto-generated.
- **Configuration via environment variables (`HOST`, `PORT`, `DEBUG`)** — the same code runs unchanged locally, in Docker and in Kubernetes; only the config differs.
- **Safe `DEBUG` parsing (`.lower() == "true"`)** — `bool("False")` is `True` in Python, so a naive cast would enable debug mode in production.
- **Timezone-aware datetimes (UTC)** — mixing naive and aware datetimes raises `TypeError`, and UTC avoids time-zone confusion between servers.
- **JSON error handlers for 404/500** — clients always get machine-readable JSON, consistent with the rest of the API.
- **Structured logging instead of `print()`** — every log line has a timestamp and level, so logs can be filtered and collected by monitoring tools.
- **Cheap `/health` endpoint** — no DB or external calls, so it is fast and safe to poll as a Kubernetes liveness/readiness probe.
- **PEP 8 grouped imports** — stdlib → third-party order makes dependencies easy to see and keeps linters happy.

## 3. API Documentation

### `GET /`

Request:

```bash
curl http://localhost:5000/
```

Response (`200 OK`):

```json
{
  "service": {
    "name": "devops-info-service",
    "version": "1.0.0",
    "description": "DevOps course info service",
    "framework": "Flask"
  },
  "system": {
    "hostname": "DESKTOP-TMCA4LB",
    "platform": "Windows",
    "platform_version": "10.0.19045",
    "architecture": "AMD64",
    "cpu_count": 12,
    "python_version": "3.15.2"
  },
  "runtime": {
    "uptime_seconds": 31,
    "uptime_human": "0 hours, 0 minutes",
    "current_time": "2026-12-06T16:09:15.615396+00:00",
    "timezone": "UTC"
  },
  "request": {
    "client_ip": "127.0.0.1",
    "user_agent": "curl/8.x",
    "method": "GET",
    "path": "/"
  },
  "endpoints": [
    {"path": "/", "method": "GET", "description": "Service, system and runtime information"},
    {"path": "/health", "method": "GET", "description": "Health check"}
  ]
}
```

### `GET /health`

Request:

```bash
curl http://localhost:5000/health
```

Response (`200 OK`):

```json
{
  "status": "healthy",
  "timestamp": "2026-12-06T16:15:02.123456+00:00",
  "uptime_seconds": 120
}
```

### Errors

Request to an unknown path:

```bash
curl http://localhost:5000/nope
```

Response (`404 Not Found`):

```json
{
  "error": "Not Found",
  "message": "Endpoint /nope does not exist",
  "status": 404
}
```

## 4. Testing Evidence

> Run on Windows 10 / PowerShell, so `curl.exe` is used instead of `curl`, `NUL` instead of `/dev/null`, and `$env:PORT="8080"` instead of `PORT=8080`.

### Full info JSON

```
PS> curl.exe -s http://localhost:5000/ | jq .
(ВСТАВ СВІЙ ВИВІД)
```

### Health check

```
PS> curl.exe -s http://localhost:5000/health | jq .
(ВСТАВ СВІЙ ВИВІД)
```

### 404 handler

```
PS> curl.exe -s -o NUL -w "HTTP %{http_code}\n" http://localhost:5000/nope
HTTP 404
```

### Custom port via env var

```
PS> $env:PORT="8080"; python app.py
(ВСТАВ СТАРТОВІ РЯДКИ СЕРВЕРА)

PS> curl.exe -s http://localhost:8080/health | jq .
(ВСТАВ СВІЙ ВИВІД)
```
### Project files

```
$ find app_python -maxdepth 2 -type f | sort
app_python/.gitignore
app_python/app.py
app_python/docs/LAB01.md
app_python/README.md
app_python/requirements.txt
app_python/tests/__init__.py
app_python/venv/.gitignore
app_python/venv/pyvenv.cfg
```

## 5. Challenges & Solutions

**Legacy `py` launcher.** After installing Python through the new Python Install
Manager, `py list` failed with `can't open file '...\list'`. `where py` showed two
`py.exe` files, and the old "Python Launcher" came first in PATH, so it treated
`list` as a script name. Uninstalling the legacy launcher fixed it.

**Env vars in PowerShell.** `PORT=8080 python app.py` from the lab is bash syntax
and fails in PowerShell (`The term 'PORT=8080' is not recognized`). In PowerShell
the equivalent is `$env:PORT="8080"; python app.py`; the variable stays set for
the session, so I remove it afterwards with `Remove-Item Env:PORT`.

**`venv` activation blocked.** `venv\Scripts\activate` failed with "running scripts
is disabled on this system". Running
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once allowed local scripts
for my user only.

## 6. GitHub Community
GitHub: nazarkomarko2009-eng

Starring a project shows its maintainers that people actually use and value their work, and more stars make the project easier to find on GitHub, which brings new users and contributors. Following other developers lets me see what they build and star in my feed, so I discover useful tools and learn from how experienced people organize their code. It also makes it easier to connect with classmates and work together on labs.