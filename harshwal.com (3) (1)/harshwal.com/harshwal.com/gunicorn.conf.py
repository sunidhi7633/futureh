"""Gunicorn config for hcllp / harshwal.com production deployment."""
import multiprocessing
import os

# Bind to all interfaces on port 8000 by default; override via $PORT.
bind = os.environ.get("GUNICORN_BIND", "0.0.0.0:8000")

# Workers: (2 * CPU) + 1 is a sensible default for IO-bound Django apps.
workers = int(os.environ.get(
    "GUNICORN_WORKERS",
    multiprocessing.cpu_count() * 2 + 1,
))

# threads = 2 lets each worker share IO without ballooning memory.
threads = int(os.environ.get("GUNICORN_THREADS", 2))

# sync worker is fine for Django; switch to "gthread" if threads > 1 needed.
worker_class = os.environ.get("GUNICORN_WORKER_CLASS", "gthread")

# Timeouts
timeout = int(os.environ.get("GUNICORN_TIMEOUT", 60))
graceful_timeout = 30
keepalive = 5

# Limits: recycle workers periodically to mitigate memory leaks.
max_requests = 1000
max_requests_jitter = 100

# Logging — gunicorn writes access logs to stdout; nginx in front for HTTPS.
accesslog = "-"
errorlog = "-"
loglevel = os.environ.get("GUNICORN_LOGLEVEL", "info")