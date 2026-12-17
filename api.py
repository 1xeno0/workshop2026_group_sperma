"""Start the Flask API: python api.py  ->  http://127.0.0.1:7788

Env: PORT (default 7788), HOST (default 127.0.0.1), CORS_ORIGINS (see api/server.py).
Production: gunicorn -b 0.0.0.0:$PORT api.server:app
"""

import os

from api.server import app

if __name__ == "__main__":
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", "7788")))
