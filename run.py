"""Ponto de entrada: `python run.py` (desenvolvimento) ou `gunicorn run:app` (produção)."""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
