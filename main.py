import tkinter as tk

from core.config import load_gemini_config
from core.bot_brain import BotBrain
from ui.chat_ui import ChatUI

from core.bot_brain import BotBrain

cfg = load_gemini_config()


def main():
    model = BotBrain(cfg["api_key"])
    root = tk.Tk()
    app = ChatUI(root, model)
    app.run()


if __name__ == "__main__":
    main()
