#!/bin/bash

# Ensure Ollama service is running
/opt/homebrew/bin/brew services start ollama

echo "Waiting for mistral model to be pulled..."
while ! /opt/homebrew/bin/ollama list | grep -q "mistral"; do
    sleep 10
done

echo "Mistral is pulled! Preparing UI script..."

source .venv/bin/activate
jupyter nbconvert --to script 04_interactive_demo.ipynb

# Append a keep-alive loop to the converted script so the daemon thread is not killed
cat << 'EOF' >> 04_interactive_demo.py

if __name__ == "__main__":
    import time
    print("Application is running. Press Ctrl+C to exit.")
    try:
        while True:
            time.sleep(100)
    except KeyboardInterrupt:
        print("Shutting down.")
EOF

echo "Starting the Interactive Demo..."
python 04_interactive_demo.py
