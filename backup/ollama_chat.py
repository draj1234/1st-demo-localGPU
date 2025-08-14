import tkinter as tk
from tkinter import scrolledtext, Entry, Button, END, DISABLED, NORMAL
import requests
import json
import threading

class OllamaChatApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Ollama Chat Interface - qwen3-coder:30b")
        self.root.geometry("800x600")
        
        # Ollama server configuration
        self.ollama_url = "http://192.168.1.13:11434"
        self.model_name = "qwen3-coder:30b"
        
        # Create GUI components
        self.create_widgets()
        
        # Conversation history
        self.conversation_history = []
        
    def create_widgets(self):
        # Chat display area
        self.chat_display = scrolledtext.ScrolledText(
            self.root, 
            wrap=tk.WORD, 
            state=DISABLED,
            font=("Arial", 10)
        )
        self.chat_display.pack(padx=10, pady=10, fill=tk.BOTH, expand=True)
        
        # Input frame
        input_frame = tk.Frame(self.root)
        input_frame.pack(padx=10, pady=10, fill=tk.X)
        
        # Message entry
        self.message_entry = Entry(input_frame, font=("Arial", 12))
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        self.message_entry.bind("<Return>", lambda event: self.send_message())
        
        # Send button
        send_button = Button(input_frame, text="Send", command=self.send_message, font=("Arial", 10))
        send_button.pack(side=tk.RIGHT, padx=(5, 0))
        
        # Clear button
        clear_button = Button(input_frame, text="Clear", command=self.clear_chat, font=("Arial", 10))
        clear_button.pack(side=tk.RIGHT, padx=(0, 5))
        
        # Status label
        self.status_label = tk.Label(self.root, text="Ready", font=("Arial", 9))
        self.status_label.pack(pady=(0, 10))
        
        # Add initial welcome message
        self.add_message("System", "Welcome to Ollama Chat Interface!\nConnected to: qwen3-coder:30b\nServer: http://192.168.1.13:11434")
        
    def add_message(self, sender, message):
        """Add a message to the chat display"""
        self.chat_display.config(state=NORMAL)
        self.chat_display.insert(tk.END, f"{sender}: {message}\n\n")
        self.chat_display.config(state=DISABLED)
        self.chat_display.yview(tk.END)
        
    def send_message(self):
        """Send user message to Ollama and display response"""
        user_message = self.message_entry.get().strip()
        if not user_message:
            return
            
        # Add user message to chat
        self.add_message("You", user_message)
        
        # Clear input field
        self.message_entry.delete(0, END)
        
        # Disable input while processing
        self.message_entry.config(state=DISABLED)
        self.status_label.config(text="Thinking...")
        
        # Run Ollama request in separate thread to avoid blocking GUI
        thread = threading.Thread(target=self.get_ollama_response, args=(user_message,))
        thread.daemon = True
        thread.start()
        
    def get_ollama_response(self, user_message):
        """Get response from Ollama server"""
        try:
            # Prepare the payload for Ollama API
            payload = {
                "model": self.model_name,
                "prompt": user_message,
                "stream": False  # Set to True if you want streaming responses
            }
            
            # Send request to Ollama
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data.get("response", "No response received")
                
                # Add AI response to chat
                self.root.after(0, self.add_message, "AI", ai_response)
                self.root.after(0, self.status_label.config, text="Ready")
            else:
                error_msg = f"Error {response.status_code}: {response.text}"
                self.root.after(0, self.add_message, "System", f"Error: {error_msg}")
                self.root.after(0, self.status_label.config, text="Error occurred")
                
        except requests.exceptions.RequestException as e:
            error_msg = f"Connection Error: {str(e)}"
            self.root.after(0, self.add_message, "System", f"Error: {error_msg}")
            self.root.after(0, self.status_label.config, text="Connection Error")
        except Exception as e:
            error_msg = f"Unexpected Error: {str(e)}"
            self.root.after(0, self.add_message, "System", f"Error: {error_msg}")
            self.root.after(0, self.status_label.config, text="Error occurred")
        finally:
            # Re-enable input
            self.root.after(0, self.message_entry.config, state=NORMAL)
            self.root.after(0, self.message_entry.focus)
            
    def clear_chat(self):
        """Clear the chat display"""
        self.chat_display.config(state=NORMAL)
        self.chat_display.delete(1.0, END)
        self.chat_display.config(state=DISABLED)
        self.add_message("System", "Chat cleared. Start a new conversation!")

def main():
    root = tk.Tk()
    app = OllamaChatApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
