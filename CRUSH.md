# CRUSH Configuration for Ollama Chat Interface

## Project Structure
- `app.py`: Flask web interface for chat
- `ollama_chat.py`: Tkinter desktop chat application
- `qwen_client.py`: Simple Ollama client for testing

## Build/Run Commands
```bash
# Install dependencies
pip install requests flask ollama

# Run Flask web app
python app.py

# Run Tkinter desktop app
python ollama_chat.py

# Run test client
python qwen_client.py
```

## Code Style Guidelines
- Use Python 3.x with type hints where possible
- Follow PEP 8 formatting standards
- Use descriptive variable and function names (snake_case)
- Keep functions focused and modular
- Handle errors gracefully with try/except blocks
- Use docstrings for classes and functions
- Prefer f-strings for string formatting
- Organize imports alphabetically, separate standard library from third-party
- Use constants for configuration values (URLs, model names)

## Testing
- No formal test suite exists yet
- Test functionality by running each script individually
- Verify Ollama server connectivity before testing

## Linting
```bash
# Use pylint for linting
pylint *.py
```

## Configuration
- Ollama server URL: http://192.168.1.13:11434
- Model name: qwen3-coder:30b