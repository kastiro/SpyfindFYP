#!/bin/bash
cd /Users/islamkastero/spyfind
source venv/bin/activate
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
