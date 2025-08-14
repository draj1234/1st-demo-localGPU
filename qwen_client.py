import ollama
import time
from flask import Flask, render_template_string, request, jsonify

app = Flask(__name__)

# Basic HTML template for the chat interface
html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Local Ollama Chat</title>
    <style>
        body { font-family: sans-serif; max-width: 800px; margin: auto; padding: 20px; background-color: #f0f2f5; }
        #status-bar { padding: 10px; text-align: center; font-weight: bold; }
        .status-ok { background-color: #d4edda; color: #155724; }
        .status-warn { background-color: #fff3cd; color: #856404; }
        .status-err { background-color: #f8d7da; color: #721c24; }
        #chatbox { height: 400px; overflow-y: scroll; border: 1px solid #ccc; padding: 10px; border-radius: 5px; background-color: white; }
        .user-message { text-align: right; color: #007bff; }
        .ai-message { text-align: left; color: #28a745; }
        #message-input { width: 100%; padding: 10px; margin-top: 10px; box-sizing: border-box; }
        #send-button { padding: 10px; margin-top: 10px; width: 100%; }
    </style>
</head>
<body>
    <h1>Local Ollama Chat</h1>
    <div id="status-bar" class="status-warn">Checking server status...</div>
    <div id="chatbox"></div>
    <textarea id="message-input" placeholder="Type your message here..."></textarea>
    <button id="send-button">Send</button>

    <script>
        const chatbox = document.getElementById('chatbox');
        const input = document.getElementById('message-input');
        const sendButtonவானம் மழை - Demo

மேகங்கள் பறக்கும் வானம் போல,
உன் கண்களில் நீர் ததும்புகின்றது.
மழைத்துளிகள் பொழியும் இரவில்,
உன் நினைவுகள் என்னை தாங்குகின்றன. = document.getElementById('send-button');
        const statusBar = document.getElementById('status-bar');

        sendButton.addEventListener('click', sendMessage);
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });

        // Function to check the server's health
        async function checkHealth() {
            try {
                const response = await fetch('/health');
                const data = await response.json();
                if (data.status === 'ok') {
                    statusBar.className = 'status-ok';
                    statusBar.innerText = 'Server is ready!';
                    sendButton.disabled = false;
                    input.disabled = false;
                } else {
                    statusBar.className = 'status-err';
                    statusBar.innerText = 'Server is offline. Retrying...';
                    sendButton.disabled = true;
                    input.disabled = true;
                }
            } catch (error) {
                statusBar.className = 'status-err';
                statusBar.innerText = 'Server is offline. Retrying...';
                sendButton.disabled = true;
                input.disabled = true;
            }
        }

        // Poll the server health every 5 seconds
        setInterval(checkHealth, 5000);
        checkHealth(); // Initial check

        async function sendMessage() {
            const userMessage = input.value;
            if (userMessage.trim() === '') return;

            // Display user message
            chatbox.innerHTML += `<div class="user-message">You: ${userMessage}</div>`;
            input.value = '';
            chatbox.scrollTop = chatbox.scrollHeight;

            // Display AI thinking message
            const aiThinking = document.createElement('div');
            aiThinking.innerHTML = 'AI: Thinking...';
            aiThinking.className = 'ai-message';
            chatbox.appendChild(aiThinking);
            chatbox.scrollTop = chatbox.scrollHeight;

            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ prompt: userMessage })
                });

                const data = await response.json();
                
                // Update with AI's final response
                aiThinking.innerHTML = `AI: ${data.response}`;
                chatbox.scrollTop = chatbox.scrollHeight;

            } catch (error) {
                aiThinking.innerHTML = `AI: An error occurred. Please check the server.`;
                console.error('Error:', error);
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(html_template)

@app.route('/health')
def health_check():
    """A basic health check for the Ollama server."""
    try:
        # This sends a basic API request to the Ollama server.
        # ollama.list() is a good lightweight call.
        ollama.list()
        return jsonify({'status': 'ok'})
    except Exception:
        # If any error occurs, the server is not ready.
        return jsonify({'status': 'error'}), 503

@app.route('/chat', methods=['POST'])
def chat():
    prompt = request.json.get('prompt', '')
    if not prompt:
        return jsonify({'response': 'No prompt provided.'}), 400

    try:
        # Use the ollama.generate function which is a bit more robust for single responses
        response = ollama.generate(
            model='qwen3-coder:30b',
            prompt=prompt,
        )
        ai_response = response['response']
        return jsonify({'response': ai_response})

    except Exception as e:
        print(f"Error during Ollama API call: {e}")
        return jsonify({'response': 'Sorry, I am unable to connect to the model.'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)