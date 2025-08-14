import ollama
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
        #chatbox { height: 400px; overflow-y: scroll; border: 1px solid #ccc; padding: 10px; border-radius: 5px; background-color: white; }
        .user-message { text-align: right; color: #007bff; }
        .ai-message { text-align: left; color: #28a745; }
        #message-input { width: 100%; padding: 10px; margin-top: 10px; box-sizing: border-box; }
        #send-button { padding: 10px; margin-top: 10px; width: 100%; }
    </style>
</head>
<body>
    <h1>Local Ollama Chat</h1>
    <div id="chatbox"></div>
    <textarea id="message-input" placeholder="Type your message here..."></textarea>
    <button id="send-button">Send</button>

    <script>
        const chatbox = document.getElementById('chatbox');
        const input = document.getElementById('message-input');
        const sendButton = document.getElementById('send-button');

        sendButton.addEventListener('click', sendMessage);
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                sendMessage();
            }
        });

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

@app.route('/chat', methods=['POST'])
def chat():
    prompt = request.json.get('prompt', '')
    if not prompt:
        return jsonify({'response': 'No prompt provided.'}), 400

    try:
        # Use the Ollama library to get a response from your remote server
        # This will use the OLLAMA_HOST environment variable you already set
        response = ollama.generate(
            model='qwen3-coder:30b',
            prompt=prompt,
        )
        
        # The ollama.generate function returns a dictionary with the full response
        ai_response = response['response']

        return jsonify({'response': ai_response})

    except Exception as e:
        print(f"Error during Ollama API call: {e}")
        return jsonify({'response': 'Sorry, I am unable to connect to the model.'}), 500

if __name__ == '__main__':
    # Make sure to run this script from your laptop
    # The debug=True flag allows for automatic restarts
    app.run(host='0.0.0.0', port=5000, debug=True)வானம் மழை

மேகங்கள் பறக்கும் வானம் போல,
நீர் கண்ணில் தூய்மை கொண்டு வரும்
மழை மேகம் போல,
பெருமை உள்ள நாட்டு நீர்
திரும்பும் வானம் போல,
இனிய மழை கொண்டு வரும்
மழை மேகம் போல,
சீர் மழை மேல் வானம் போல
விருப்பம் உள்ள நாட்டு நீர்
மழை மேகம் போல,
நீர் கண்ணில் தூய்மை கொண்டு வரும்