import tkinter as tk
from tkinter import scrolledtext, Entry, Button, END, DISABLED, NORMAL, messagebox, filedialog
import requests
import json
import threading
import os
from tkinter import ttk
import queue
from datetime import datetime
import time
import base64

class OllamaChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ollama Chat Interface (v3.6)")
        self.root.geometry("800x600")
        
        # Ollama server configuration from environment or defaults
        self.ollama_url = os.getenv("OLLAMA_HOST", "http://localhost:11434")
        self.model_name = tk.StringVar(root)
        self.message_queue = queue.Queue()
        self.log_window_visible = False
        self.attached_image_path = None
        self.model_capabilities = {}
        
        # Conversation history
        self.conversation_history = []
        
        # Create GUI components
        self.create_widgets()
        self.create_log_window()
        self.create_menu()
        
        # Initial model list fetch
        self.refresh_models()
        
        # Start the queue checker in the main thread
        self.check_queue()
        
    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Help Menu
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Documentation", command=self.create_help_window)
        menubar.add_cascade(label="Help", menu=help_menu)
        
    def create_help_window(self):
        help_window = tk.Toplevel(self.root)
        help_window.title("Documentation (v1.0)")
        help_window.geometry("800x600")
        
        help_text_content = """
        Ollama Client Application Documentation (v1.0)
        
        This document provides instructions for setting up the Ollama server and
        running this client application to connect to it.

        ========================================================================
        1. SERVER-SIDE SETUP (Ollama Server)
        ========================================================================

        To run Ollama on a server, you need to ensure the server meets the
        necessary hardware requirements (e.g., sufficient GPU VRAM).

        a. Install Ollama:
           Follow the official installation instructions for your server's
           operating system from the Ollama website.

        b. Run Ollama on the server:
           By default, Ollama only listens on `localhost:11434`. To make it
           accessible from other machines on your network, you need to configure
           it to listen on a specific IP address or `0.0.0.0` (all interfaces).

           Set the `OLLAMA_HOST` environment variable to the server's local IP
           address or `0.0.0.0`.

           - On Linux/macOS:
             $ export OLLAMA_HOST=0.0.0.0:11434
             $ ollama serve

           - On Windows (PowerShell):
             $ $env:OLLAMA_HOST="0.0.0.0:11434"
             $ ollama serve

           Note: You may need to configure your server's firewall to allow
           incoming traffic on port 11434.

        c. Pull Models:
           Before the client can use a model, it must be available on the server.
           You can pull models from the server's command line:
           $ ollama pull llama3.1

        ========================================================================
        2. CLIENT-SIDE SETUP (This Python App)
        ========================================================================

        a. Prerequisites:
           - Python 3.6+ installed on your PC.
           - The `requests` library installed. You can install it using pip:
             $ pip install requests
           - Network access to the server where Ollama is running.

        b. Running the application:
           You can run the application directly from the command line:
           $ python your_app_name.py

           By default, the application will attempt to connect to `localhost:11434`.
           
        c. Connecting to a remote server:
           To connect to the Ollama server you set up in Section 1, you must
           tell this client application where to find it by setting the
           `OLLAMA_HOST` environment variable on your PC.

           - On Linux/macOS:
             $ export OLLAMA_HOST=http://<server_ip_address>:11434
             $ python your_app_name.py

           - On Windows (Command Prompt):
             $ set OLLAMA_HOST=http://<server_ip_address>:11434
             $ python your_app_name.py

           Replace `<server_ip_address>` with the actual IP address of your
           Ollama server (e.g., 192.168.1.100).
        """
        
        help_text = scrolledtext.ScrolledText(help_window, wrap=tk.WORD, font=("Consolas", 10))
        help_text.insert(tk.END, help_text_content)
        help_text.pack(expand=True, fill='both', padx=10, pady=10)
        help_text.config(state=DISABLED)
        
    def create_widgets(self):
        # Header frame for model management
        header_frame = tk.Frame(self.root)
        header_frame.pack(padx=10, pady=5, fill=tk.X)
        
        tk.Label(header_frame, text="Ollama Server: {}".format(self.ollama_url)).pack(side=tk.LEFT)
        
        # Refresh models button
        refresh_button = Button(header_frame, text="Refresh Models", command=self.refresh_models)
        refresh_button.pack(side=tk.RIGHT)

        # Log toggle button
        self.log_button = Button(header_frame, text="Show Log", command=self.toggle_log_window)
        self.log_button.pack(side=tk.RIGHT, padx=5)
        
        # Model selection dropdown
        self.model_menu = ttk.Combobox(header_frame, textvariable=self.model_name, state="readonly")
        self.model_menu.pack(side=tk.RIGHT, padx=(5, 5))
        self.model_menu.bind("<<ComboboxSelected>>", self.on_model_select)

        # Model capabilities label
        self.capability_label = tk.Label(header_frame, text="", fg="blue", font=("Arial", 10, "bold"))
        self.capability_label.pack(side=tk.RIGHT, padx=5)
        
        # Chat display area
        self.chat_display = scrolledtext.ScrolledText(
            self.root, 
            wrap=tk.WORD, 
            state=DISABLED,
            font=("Arial", 10)
        )
        self.chat_display.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Input and action frame
        input_frame = tk.Frame(self.root)
        input_frame.pack(padx=10, pady=10, fill=tk.X)
        
        # Attach image button
        self.attach_button = Button(input_frame, text="Attach Image", command=self.select_image, state=DISABLED)
        self.attach_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Label to show attached image name
        self.attached_image_label = tk.Label(input_frame, text="No image attached", fg="gray")
        self.attached_image_label.pack(side=tk.LEFT, fill=tk.X, expand=False)
        
        # Message entry
        self.message_entry = Entry(input_frame, font=("Arial", 12))
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5, padx=5)
        self.message_entry.bind("<Return>", lambda event: self.send_message())
        
        # Send button
        send_button = Button(input_frame, text="Send", command=self.send_message)
        send_button.pack(side=tk.LEFT, padx=(5, 0))
        
        # Clear button
        clear_button = Button(input_frame, text="Clear", command=self.clear_chat)
        clear_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Status label
        self.status_label = tk.Label(self.root, text="Ready", font=("Arial", 9))
        self.status_label.pack(pady=(0, 5))
        
        # Model actions frame
        model_actions_frame = tk.Frame(self.root)
        model_actions_frame.pack(pady=(0, 10))
        
        self.load_button = Button(model_actions_frame, text="Load Selected Model", command=self.load_model)
        self.load_button.pack(side=tk.LEFT, padx=5)

        # Nerd status frame
        nerd_status_frame = tk.LabelFrame(self.root, text="Nerd Status", padx=10, pady=5)
        nerd_status_frame.pack(padx=10, pady=(0, 10), fill=tk.X)
        
        self.metrics = {
            "total_duration": tk.StringVar(value="Total Duration: N/A"),
            "load_duration": tk.StringVar(value="Load Duration: N/A"),
            "prompt_eval_count": tk.StringVar(value="Prompt Tokens: N/A"),
            "response_eval_count": tk.StringVar(value="Response Tokens: N/A"),
            "eval_speed": tk.StringVar(value="Eval Speed: N/A")
        }

        for metric_name, var in self.metrics.items():
            ttk.Label(nerd_status_frame, textvariable=var).pack(side=tk.LEFT, padx=10)

    def create_log_window(self):
        self.log_window = tk.Toplevel(self.root)
        self.log_window.title("API Log")
        self.log_window.geometry("600x400")
        self.log_window.protocol("WM_DELETE_WINDOW", self.toggle_log_window)
        
        self.log_text = scrolledtext.ScrolledText(self.log_window, wrap=tk.WORD, font=("Consolas", 8))
        self.log_text.pack(expand=True, fill='both')
        self.log_window.withdraw()

    def toggle_log_window(self):
        if self.log_window_visible:
            self.log_window.withdraw()
            self.log_button.config(text="Show Log")
        else:
            self.log_window.deiconify()
            self.log_button.config(text="Hide Log")
        self.log_window_visible = not self.log_window_visible

    def log_message(self, message):
        """Appends a timestamped message to the log window."""
        timestamp = datetime.now().strftime("[%Y-%m-%d %H:%M:%S]")
        self.log_text.config(state=NORMAL)
        self.log_text.insert(END, f"{timestamp} {message}\n")
        self.log_text.config(state=DISABLED)
        self.log_text.see(END)
        
    def log_section_separator(self):
        """Appends a separator line to the log window."""
        self.log_text.config(state=NORMAL)
        self.log_text.insert(END, "--------------------------------------------------\n\n")
        self.log_text.config(state=DISABLED)
        self.log_text.see(END)

    def on_model_select(self, event=None):
        """Action when a model is selected from the dropdown."""
        selected_model = self.model_name.get()
        if selected_model and selected_model != "No models found":
            self.add_message("System", f"Model selected: {selected_model}")
            self.status_label.config(text=f"Ready to chat with {selected_model}")
            
            # Start a thread to check capabilities
            thread = threading.Thread(target=self.fetch_capabilities_async, args=(selected_model,))
            thread.daemon = True
            thread.start()

    def fetch_capabilities_async(self, model_name):
        capabilities = self.get_model_capabilities(model_name)
        if capabilities:
            self.model_capabilities[model_name] = capabilities
            self.message_queue.put(('update_capabilities_ui', capabilities))
        else:
            self.message_queue.put(('update_capabilities_ui', None))

    def update_capabilities_ui(self, capabilities):
        if capabilities:
            capability_labels = []
            if capabilities.get("vision"):
                capability_labels.append("VISION")
            if capabilities.get("coding"):
                capability_labels.append("CODING")
            if capabilities.get("tools"):
                capability_labels.append("TOOLS")
            
            if capability_labels:
                self.capability_label.config(text=f"Capabilities: {', '.join(capability_labels)}")
                if capabilities.get("vision"):
                    self.attach_button.config(state=NORMAL)
                else:
                    self.attach_button.config(state=DISABLED)
            else:
                self.capability_label.config(text="Capabilities: TEXT only")
                self.attach_button.config(state=DISABLED)
        else:
            self.capability_label.config(text="Capabilities: N/A")
            self.attach_button.config(state=DISABLED)

    def get_model_capabilities(self, model_name):
        """Fetches model information from the Ollama API and determines its capabilities."""
        url = f"{self.ollama_url}/api/show"
        payload = {"name": model_name}
        
        try:
            self.message_queue.put(('log', f"REQUEST: POST {url} for capabilities, payload: {json.dumps(payload)}"))
            response = requests.post(url, json=payload, timeout=5)
            response.raise_for_status()
            
            model_info = response.json()
            self.message_queue.put(('log', f"RESPONSE: {response.status_code}, body: {json.dumps(model_info, indent=2)}"))
            self.message_queue.put(('log_separator',))

            modelfile_content = model_info.get("modelfile", "")
            
            capabilities = {
                "vision": False,
                "text": True,
                "tools": False,
                "coding": False
            }
            
            if any(keyword in modelfile_content.lower() for keyword in ["vision", "images", "multimodal"]) or ("llava" in model_name.lower()):
                capabilities["vision"] = True
            
            if "coder" in model_name.lower() or "code" in model_name.lower():
                capabilities["coding"] = True
            
            if any(keyword in modelfile_content.lower() for keyword in ["tools", "tool_use"]):
                capabilities["tools"] = True
            
            return capabilities

        except requests.exceptions.RequestException as e:
            self.message_queue.put(('log', f"Error checking capabilities for {model_name}: {e}"))
            self.message_queue.put(('log_separator',))
            return None

    def refresh_models(self):
        """Fetches the list of models from the Ollama server and updates the dropdown."""
        self.status_label.config(text="Fetching model list...")
        thread = threading.Thread(target=self.fetch_models_async)
        thread.daemon = True
        thread.start()

    def fetch_models_async(self):
        """Asynchronously fetches models."""
        try:
            self.message_queue.put(('log', f"REQUEST: GET {self.ollama_url}/api/tags"))
            
            start_time = time.time()
            response = requests.get(f"{self.ollama_url}/api/tags", timeout=10)
            end_time = time.time()
            duration = end_time - start_time

            self.message_queue.put(('log', f"RESPONSE: {response.status_code} ({duration:.2f}s)"))
            self.message_queue.put(('log', f"Body: {response.text}"))
            self.message_queue.put(('log_separator',))

            if response.status_code == 200:
                data = response.json()
                model_names = [model['name'] for model in data.get('models', [])]
                self.message_queue.put(('update_models', model_names))
            else:
                self.message_queue.put(('update_models', []))
                self.message_queue.put(('add_message', "System", f"Error fetching models: {response.status_code} - {response.text}"))
        except requests.exceptions.RequestException as e:
            self.message_queue.put(('update_models', []))
            self.message_queue.put(('add_message', "System", f"Connection Error: Could not reach Ollama server. Error: {str(e)}"))
        finally:
            self.message_queue.put(('update_status', "Ready"))

    def update_model_list(self, model_names):
        """Updates the model dropdown with fetched model names."""
        self.model_menu['values'] = model_names
        if model_names:
            # Check if the current model is still in the list, otherwise select the first one
            current_model = self.model_name.get()
            if current_model not in model_names:
                self.model_name.set(model_names[0])
            self.add_message("System", f"Found {len(model_names)} models on server.")
            self.on_model_select()
        else:
            self.model_name.set("No models found")
            self.add_message("System", "No models found. Please check your Ollama server and network.")
            self.update_capabilities_ui(None)
            
    def load_model(self):
        """Sends a test prompt to the selected model to load it into VRAM."""
        model_to_load = self.model_name.get()
        if model_to_load and model_to_load != "No models found":
            self.add_message("System", f"Attempting to load {model_to_load}...")
            self.status_label.config(text=f"Loading {model_to_load}...")
            thread = threading.Thread(target=self.send_test_prompt, args=(model_to_load,))
            thread.daemon = True
            thread.start()

    def send_test_prompt(self, model_name):
        """Sends a simple prompt to a model to force it to load."""
        try:
            payload = {
                "model": model_name,
                "prompt": "hi",
                "stream": False
            }
            self.message_queue.put(('log', f"REQUEST: POST {self.ollama_url}/api/generate, payload: {json.dumps(payload)}"))
            
            response = requests.post(f"{self.ollama_url}/api/generate", json=payload, timeout=60)
            
            self.message_queue.put(('log', f"RESPONSE: {response.status_code}, body: {response.text}"))
            self.message_queue.put(('log_separator',))

            if response.status_code == 200:
                self.message_queue.put(('add_message', "System", f"Model {model_name} successfully loaded."))
                data = response.json()
                self.message_queue.put(('update_metrics', data))
            else:
                self.message_queue.put(('add_message', "System", f"Error loading model {model_name}. Status: {response.status_code} - {response.text}"))
        except requests.exceptions.RequestException as e:
            self.message_queue.put(('add_message', "System", f"Error loading model {model_name}: {str(e)}"))
        finally:
            self.message_queue.put(('update_status', "Ready"))
            
    def add_message(self, sender, message):
        """Add a message to the chat display"""
        self.chat_display.config(state=NORMAL)
        self.chat_display.insert(tk.END, f"{sender}: {message}\n\n")
        self.chat_display.config(state=DISABLED)
        self.chat_display.yview(tk.END)
        
    def select_image(self):
        """Open a file dialog to select an image file."""
        file_path = filedialog.askopenfilename(
            title="Select an Image",
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg")]
        )
        if file_path:
            self.attached_image_path = file_path
            self.attached_image_label.config(text=os.path.basename(file_path), fg="black")
        
    def send_message(self):
        """Send user message to Ollama and display response"""
        user_message = self.message_entry.get().strip()
        model_to_use = self.model_name.get()
        
        if not user_message and not self.attached_image_path:
            return
        
        if self.attached_image_path and not self.model_capabilities.get(model_to_use, {}).get("vision"):
            messagebox.showerror("Model Error", "The selected model does not support vision. Please select a vision model or remove the attached image.")
            return

        # Corrected logic: Append the image placeholder to the prompt if an image is attached.
        if self.attached_image_path:
            prompt_with_image = f"{user_message} [img-0]"
            self.add_message("You", f"{user_message} (with image {os.path.basename(self.attached_image_path)})")
        else:
            prompt_with_image = user_message
            self.add_message("You", user_message)

        self.message_entry.delete(0, END)
        self.message_entry.config(state=DISABLED)
        self.status_label.config(text="Thinking...")

        thread = threading.Thread(target=self.get_ollama_response, args=(prompt_with_image, model_to_use, self.attached_image_path))
        thread.daemon = True
        thread.start()
        
    def get_ollama_response(self, user_message, model_name, image_path):
        """Get response from Ollama server"""
        try:
            payload = {
                "model": model_name,
                "prompt": user_message,
                "stream": False
            }
            
            if image_path:
                with open(image_path, "rb") as image_file:
                    image_data = base64.b64encode(image_file.read()).decode('utf-8')
                
                payload["images"] = [image_data]
            
            self.message_queue.put(('log', f"REQUEST: POST {self.ollama_url}/api/generate, payload: {json.dumps(payload, indent=2)}"))
            
            response = requests.post(f"{self.ollama_url}/api/generate", json=payload, timeout=600)
            
            self.message_queue.put(('log', f"RESPONSE: {response.status_code}, body: {response.text}"))
            self.message_queue.put(('log_separator',))

            if response.status_code == 200:
                data = response.json()
                ai_response = data.get("response", "No response received")
                self.message_queue.put(('add_message', "AI", ai_response))
                self.message_queue.put(('update_metrics', data))
                self.message_queue.put(('update_status', f"Ready with {model_name}"))
            else:
                error_msg = f"Error {response.status_code}: {response.text}"
                self.message_queue.put(('add_message', "System", f"Error: {error_msg}"))
                self.message_queue.put(('update_status', "Error occurred"))
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Connection Error: {str(e)}"
            self.message_queue.put(('add_message', "System", f"Error: {error_msg}"))
            self.message_queue.put(('update_status', "Connection Error"))
        except Exception as e:
            error_msg = f"Unexpected Error: {str(e)}"
            self.message_queue.put(('add_message', "System", f"Error: {error_msg}"))
            self.message_queue.put(('update_status', "Error occurred"))
        finally:
            self.message_queue.put(('clear_image',))
            self.message_queue.put(('enable_entry',))

    def clear_chat(self):
        """Clear the chat display and attached image."""
        self.chat_display.config(state=NORMAL)
        self.chat_display.delete(1.0, END)
        self.chat_display.config(state=DISABLED)
        self.add_message("System", "Chat cleared. Start a new conversation!")
        self.clear_attached_image()

    def clear_attached_image(self):
        """Clears the attached image state."""
        self.attached_image_path = None
        self.attached_image_label.config(text="No image attached", fg="gray")
        
    def format_duration(self, nanoseconds):
        """Converts nanoseconds to a human-readable format (ms or s)."""
        milliseconds = nanoseconds / 1_000_000
        if milliseconds >= 1000:
            return f"{milliseconds / 1000:.2f}s"
        else:
            return f"{milliseconds:.2f}ms"

    def update_metrics(self, data):
        """Updates the Nerd Status labels with the latest metrics."""
        
        # Get durations and token counts
        total_duration_ns = data.get("total_duration", 0)
        load_duration_ns = data.get("load_duration", 0)
        prompt_count = data.get("prompt_eval_count", 0)
        response_count = data.get("eval_count", 0)
        eval_duration_ns = data.get("eval_duration", 0)
        
        # Calculate eval speed
        eval_speed = 0
        if eval_duration_ns > 0:
            eval_duration_s = eval_duration_ns / 1_000_000_000
            eval_speed = response_count / eval_duration_s
        
        self.metrics["total_duration"].set(f"Total: {self.format_duration(total_duration_ns)}")
        self.metrics["load_duration"].set(f"Load: {self.format_duration(load_duration_ns)}")
        self.metrics["prompt_eval_count"].set(f"Prompt Tokens: {prompt_count}")
        self.metrics["response_eval_count"].set(f"Response Tokens: {response_count}")
        self.metrics["eval_speed"].set(f"Eval Speed: {eval_speed:.2f} tokens/s")

    def check_queue(self):
        try:
            while True:
                task = self.message_queue.get_nowait()
                task_type = task[0]
                
                if task_type == 'update_models':
                    self.update_model_list(task[1])
                elif task_type == 'add_message':
                    self.add_message(task[1], task[2])
                elif task_type == 'update_status':
                    self.status_label.config(text=task[1])
                elif task_type == 'enable_entry':
                    self.message_entry.config(state=NORMAL)
                    self.message_entry.focus()
                elif task_type == 'refresh_models':
                    self.refresh_models()
                elif task_type == 'log':
                    self.log_message(task[1])
                elif task_type == 'log_separator':
                    self.log_section_separator()
                elif task_type == 'update_metrics':
                    self.update_metrics(task[1])
                elif task_type == 'clear_image':
                    self.clear_attached_image()
                elif task_type == 'update_capabilities_ui':
                    self.update_capabilities_ui(task[1])

        except queue.Empty:
            pass
        finally:
            self.root.after(100, self.check_queue)

def main():
    root = tk.Tk()
    try:
        app = OllamaChatApp(root)
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Application Error", f"Failed to start application: {str(e)}")
        root.destroy()

if __name__ == "__main__":
    main()