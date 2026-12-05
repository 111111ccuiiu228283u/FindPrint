# FindPrint Render backend

This folder contains the Python search API for the FindPrint GitHub Pages website.

Render settings:
- Language: Python 3
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`

The service provides:
- `/` — a simple server status message
- `/api/search?q=Benchy` — searches MakerWorld and returns model data

After deploying, update `index.html` so its fetch URL uses your Render address:
`https://YOUR-SERVICE.onrender.com/api/search?q=`
