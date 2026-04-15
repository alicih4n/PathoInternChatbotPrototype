<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>start.sh</title>
    <style>
        body { font-family: monospace; white-space: pre-wrap; padding: 20px; }
    </style>
</head>
<body>
&lt;!DOCTYPE html&gt;
&lt;html&gt;
&lt;head&gt;
    &lt;meta charset=&quot;UTF-8&quot;&gt;
    &lt;title&gt;start.sh&lt;/title&gt;
    &lt;style&gt;
        body { font-family: monospace; white-space: pre-wrap; padding: 20px; }
    &lt;/style&gt;
&lt;/head&gt;
&lt;body&gt;
#!/bin/bash

# Ensure Ollama service is running
/opt/homebrew/bin/brew services start ollama

echo &amp;quot;Waiting for mistral model to be pulled...&amp;quot;
while ! /opt/homebrew/bin/ollama list | grep -q &amp;quot;mistral&amp;quot;; do
    sleep 10
done

echo &amp;quot;Mistral is pulled! Preparing UI script...&amp;quot;

source .venv/bin/activate
jupyter nbconvert --to script 04_interactive_demo.ipynb

# Append a keep-alive loop to the converted script so the daemon thread is not killed
cat &amp;lt;&amp;lt; &amp;#x27;EOF&amp;#x27; &amp;gt;&amp;gt; 04_interactive_demo.py

if __name__ == &amp;quot;__main__&amp;quot;:
    import time
    print(&amp;quot;Application is running. Press Ctrl+C to exit.&amp;quot;)
    try:
        while True:
            time.sleep(100)
    except KeyboardInterrupt:
        print(&amp;quot;Shutting down.&amp;quot;)
EOF

echo &amp;quot;Starting the Interactive Demo...&amp;quot;
python 04_interactive_demo.py

&lt;/body&gt;
&lt;/html&gt;
</body>
</html>