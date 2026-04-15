#!/bin/bash
echo "Starting the Classical ML Chatbot UI..."
# Assuming miniconda path or standard python
./.venv/bin/python -m uvicorn app:app --host 127.0.0.1 --port 7860 --reload
