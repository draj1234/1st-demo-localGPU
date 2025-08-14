# Ollama Chat Interface

A simple Tkinter-based chat interface that communicates with a local Ollama server running the qwen3-coder:30b model.

## Features

- Clean chat interface with message history display
- Real-time communication with Ollama server
- Error handling for connection issues
- Clear conversation functionality
- Responsive GUI with scrollable chat window

## Requirements

- Python 3.x
- Tkinter (usually included with Python)
- requests library
- Ollama server running qwen3-coder:30b model at http://192.168.1.13:11434

## Installation

1. Make sure you have Python installed on your system
2. Install the required dependencies:
   ```
   pip install requests
   ```

## Usage

1. Ensure your Ollama server is running at http://192.168.1.13:11434 with the qwen3-coder:30b model
2. Run the application:
   ```
   python ollama_chat.py
   ```
3. Type your messages in the input field and press Enter or click Send
4. Use Clear button to reset the conversation

## Configuration

The Ollama server URL and model name are configured at the top of the `ollama_chat.py` file:
```python
self.ollama_url = "http://192.168.1.13:11434"
self.model_name = "qwen3-coder:30b"
```

## Troubleshooting

- If you get connection errors, verify that your Ollama server is running and accessible at the specified URL
- Make sure the qwen3-coder:30b model is pulled and running in Ollama
- Check that your firewall settings allow connections to port 11434
