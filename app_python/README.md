# DevOps Info Service

## Overview 

A small Flask web service that reports information about itself, the host system,
its runtime and the incoming request as JSON. It also exposes a lightweight
`/health` endpoint for liveness/readiness checks. It is the base application for
the DevOps course labs (Docker, CI, Kubernetes).

## Prerequisites

- Python 3.12 (tasted on 3.15)
- Windows 10/11, Linux or macOS
- `pip

## INstlation 

python -m venv venv 

# Linux / macOS
source venv\bin\activate 
# Windows (Powershell)
venv\Scripts\activate 

pip install -r requirements.txt

## Running 

Default (`0.0.0.0:5000`):

```bash
python app.py 
```

Custom port / host:

```bash
# Linux / macOS 
PORT=8080 python app.py 
HOST=127.0.0.1 PORT=3000 python app.py 

#Windows (PowerShell)
$env:PORT="8080"; python app.py


Check it works:  


```bash
curl http://localhost:5000/health
```


## API Endpoints

| Method | Path      | Description                                              |
|--------|-----------|----------------------------------------------------------|
| GET    | `/`       | Service, system, runtime and request info + endpoint list |
| GET    | `/health` | Health check: `status`, `timestamp`, `uptime_seconds`    |

Unknown paths return a JSON `404`, server errors return a JSON `500`.

## Configuration

| Variable | Default   | Purpose                                       |
|----------|-----------|-----------------------------------------------|
| `HOST`   | `0.0.0.0` | Interface to bind to (`0.0.0.0` = all)        |
| `PORT`   | `5000`    | TCP port to listen on                         |
| `DEBUG`  | `False`   | Flask debug mode (`true` to enable; never in production) |
