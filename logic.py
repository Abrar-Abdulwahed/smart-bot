import google.generativeai as genai 
import os
import json
import time
from PIL import Image

INSTRUCTIONS = """
1. Send any message to get AI response.
2. Send /clear to delete memory.
3. Send /image to upload image.
4. Send /bye to close the app
"""
class BotBrain:
    def __init__(self, api_key):
        self.API_KEY = api_key
        self.memory_file = "bot_memory.json"
        self.history = []


        try:
            genai.configure(api_key=self.API_KEY)
            self.model = genai.GenerativeModel(model_name="gemini-2.5-flash")
            self.load_memory()
            self.chat_session = self.model.start_chat(history=self.history)
            print("Connected to gemini")
        except Exception as e:
            print(f"{e}")

    def load_memory(self):
        if os.path.exists(self.memory_file):
            try:
                with open(self.memory_file, "r", encoding="utf-8") as file:
                    data = file.read()
                    self.history = json.loads(data)
            except Exception as e:
                print("Error while loading the memory", e)

    def save_memeory(self):
        history = []
        gemini_history = self.chat_session.history
        for message in gemini_history:
            parts = [part.text for part in message.parts if part.text]
            if parts:
                history.append(
                    {
                        "role": message.role,
                        "parts": parts
                    }
                )
            try:
                with open(self.memory_file, 'w', encoding='utf-8') as file:
                    json.dump(history, file, indent=4)
            except Exception as e:
                print(f"{e}")

    def clear_memory(self):
        try:
            if os.path.exists(self.memory_file):
                os.remove(self.memory_file)
            self.history = []
            self.chat_session = self.model.start_chat(history=self.history)
            print("I forgot everything!")

        except Exception as e:
            print(f"{e}")

    def chat_with_bot(self, message, image_path = None):
        try:
            whole_message = message
            image = None
            if image_path:
                image = Image.open(image_path)
                whole_message = [message, image]
            response = self.chat_session.send_message(whole_message)
            self.save_memeory()
            return response.text
        except Exception as e:
            return f"{e}"
        
def main():
    API_KEY = "API_KEY"
    bot = BotBrain(API_KEY)
    print("Welcome to Abrar's AI Bot Assistant")
    print("Loading Instructions...")
    time.sleep(2)
    print(INSTRUCTIONS)
    while True:
        your_msg = input("You: ")
        if your_msg.strip().lower() in ["/bye", "/exit", "quit"]:
            print("Bye")
            break

        elif your_msg.strip().lower() in ["/clear", "/delete", "remove"]:
            bot.clear_memory()

        elif your_msg.strip().lower() == "/image":
            img_path = input("Enter the image path: ")
            your_question = input("What is your question about this image: ")
            response = bot.chat_with_bot(your_question, img_path)
            print(f"Bot: {response}")
        else:
            response = bot.chat_with_bot(your_msg)
            print(f"Bot: {response}")

if __name__ == "__main__":
    main()