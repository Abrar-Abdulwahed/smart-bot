import os
import json

from PIL import Image
import google.generativeai as genai
from .chat_model import ChatModel


class BotBrain(ChatModel):
    def __init__(self, api_key: str, memory_file: str = "bot_memory.json"):
        self._api_key = api_key
        self._memory_file = memory_file
        self._history= []

        genai.configure(api_key=self._api_key)
        self._model = genai.GenerativeModel(model_name="gemini-2.5-flash")
        self._load_memory()
        self._chat_session = self._model.start_chat(history=self._history)

    @property
    def history(self):
        return tuple(self._history)

    def _load_memory(self):
        if os.path.exists(self._memory_file):
            with open(self._memory_file, "r", encoding="utf-8") as f:
                data = f.read().strip()
                if data:
                    self._history = json.loads(data)

    def _save_memory(self):
        history = []
        for message in self._chat_session.history:
            parts = [part.text for part in message.parts if getattr(part, "text", None)]
            if parts:
                history.append({"role": message.role, "parts": parts})

        with open(self._memory_file, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=4, ensure_ascii=False)

        self._history = history

    def clear(self):
        if os.path.exists(self._memory_file):
            os.remove(self._memory_file)
        self._history = []
        self._chat_session = self._model.start_chat(history=self._history)

    def chat(self, message: str, image_path = None):
        whole_message = message
        if image_path:
            image = Image.open(image_path)
            whole_message = [message, image]

        response = self._chat_session.send_message(whole_message)
        self._save_memory()
        return response.text
