"""Start the API: python3 api.py  ->  http://127.0.0.1:7788

Serves the Flask app with waitress (a production WSGI server), so the same command works locally and on a server.

Env:
  HOST          bind address (default 127.0.0.1; use 0.0.0.0 on a server)
  PORT          port (default 7788)
  THREADS       worker threads (default 4)
  CORS_ORIGINS  comma-separated allowed website origins (see api/server.py)
"""

import os

from waitress import serve

from api.server import app

if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "7788"))
    print(f"API listening on http://{host}:{port}", flush=True)
    serve(app, host=host, port=port, threads=int(os.environ.get("THREADS", "4")))
