import tkinter as tk
from tkinter import filedialog
import threading
from core.chat_model import ChatModel


class ChatUI:
    def __init__(self, root: tk.Tk, model: ChatModel):
        self.root = root
        self.model = model

        self.BG_COLOR = "#0b141a"
        self.CHAT_BG = "#111b21"
        self.INPUT_BG = "#202c33"
        self.TEXT_COLOR = "#e9edef"
        self.ACCENT_COLOR = "#00a884"
        self.USER_MSG_COLOR = "#005c4b"
        self.BOT_MSG_COLOR = "#202c33"
        self.FONT_MAIN = ("Segoe UI", 11)
        self.FONT_BOLD = ("Segoe UI", 11, "bold")

        self.current_image = [None]

        self._build_window()
        self._restore_history()

    def _build_window(self):
        self.root.title("Gemini AI Assistant")
        self.root.geometry("500x700")
        self.root.configure(bg=self.BG_COLOR)

        self.chat_frame = tk.Frame(self.root, bg=self.CHAT_BG)
        self.chat_frame.pack(fill=tk.BOTH, expand=True)

        self.chat_canvas = tk.Canvas(self.chat_frame, bg=self.CHAT_BG, highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.chat_frame, orient="vertical", command=self.chat_canvas.yview)
        self.chat_window = tk.Frame(self.chat_canvas, bg=self.CHAT_BG)

        self.window_id = self.chat_canvas.create_window((0, 0), window=self.chat_window, anchor="nw")
        self.chat_canvas.configure(yscrollcommand=self.scrollbar.set)

        self.chat_canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

        self.chat_window.bind("<Configure>", self._on_configure)
        self.chat_canvas.bind("<Configure>", self._on_configure)

        self.img_status = tk.StringVar(value="")
        self.img_label = tk.Label(
            self.root, textvariable=self.img_status, bg=self.BG_COLOR, fg="#4caf50", anchor="w"
        )
        self.img_label.pack(fill=tk.X, padx=10)

        self.input_frame = tk.Frame(self.root, bg=self.BG_COLOR)
        self.input_frame.pack(fill=tk.X, padx=8, pady=8)

        self.img_btn = tk.Button(
            self.input_frame,
            text="📎",
            command=self._select_image,
            bg=self.INPUT_BG,
            fg=self.TEXT_COLOR,
            bd=0,
            font=("Segoe UI", 12),
            padx=10,
            pady=6,
        )
        self.img_btn.pack(side=tk.LEFT)

        self.entry = tk.Entry(
            self.input_frame,
            bg=self.INPUT_BG,
            fg=self.TEXT_COLOR,
            font=self.FONT_MAIN,
            bd=0,
            insertbackground="white",
        )
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=7, padx=6)
        self.entry.bind("<Return>", self._send)

        self.send_btn = tk.Button(
            self.input_frame,
            text="➤",
            command=self._send,
            bg=self.ACCENT_COLOR,
            fg="white",
            bd=0,
            font=self.FONT_BOLD,
            width=3,
            pady=6,
        )
        self.send_btn.pack(side=tk.LEFT)

        self.clear_btn = tk.Button(
            self.root,
            text="🗑",
            command=self._clear_chat,
            bg=self.BG_COLOR,
            fg="#8696a0",
            bd=0,
            font=("Segoe UI", 10),
        )
        self.clear_btn.place(relx=0.98, rely=0.01, anchor="ne")

    def _on_configure(self, event):
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))
        self.chat_canvas.itemconfig(self.window_id, width=event.width)

    def _add_message(self, text, sender = "bot"):
        bubble = tk.Frame(self.chat_window, bg=self.CHAT_BG)

        if sender == "user":
            label = tk.Label(
                bubble,
                text=text,
                bg=self.USER_MSG_COLOR,
                fg="white",
                font=self.FONT_MAIN,
                padx=12,
                pady=8,
                wraplength=320,
                justify="left",
            )
            label.pack(anchor="e", padx=10, pady=4)
        elif sender == "bot":
            label = tk.Label(
                bubble,
                text=text,
                bg=self.BOT_MSG_COLOR,
                fg="white",
                font=self.FONT_MAIN,
                padx=12,
                pady=8,
                wraplength=320,
                justify="left",
            )
            label.pack(anchor="w", padx=10, pady=4)
        else:
            label = tk.Label(
                bubble,
                text=text,
                bg=self.CHAT_BG,
                fg="#8696a0",
                font=("Segoe UI", 10, "italic"),
                padx=6,
                pady=4,
                wraplength=320,
                justify="center",
            )
            label.pack(anchor="c", pady=4)

        bubble.pack(fill="x", expand=True)
        self.root.after(50, lambda: self.chat_canvas.yview_moveto(1))

    def _select_image(self) -> None:
        path = filedialog.askopenfilename(
            filetypes=[("Images", "*.jpg;*.png;*.jpeg;*.webp;*.bmp")]
        )
        if path:
            self.current_image[0] = path
            self.img_status.set(f"📸 {os.path.basename(path)}")

    def _run_thread(self, msg: str, img_path):
        response = self.model.chat(msg, img_path)
        self.root.after(0, lambda: self._add_message(response, "bot"))
        self.root.after(0, lambda: self.send_btn.config(state=tk.NORMAL, text="➤"))

    def _clear_chat(self):
        self.model.clear()
        for widget in self.chat_window.winfo_children():
            widget.destroy()
        self._add_message("Memory Cleared", "system")

    def _send(self, event = None):
        msg = self.entry.get().strip()
        img_path = self.current_image[0]

        if msg.lower() in ["/bye", "/quit", "/exit"]:
            self.root.destroy()
            return

        if msg.lower() in ["/clear", "/delete"]:
            self._clear_chat()
            self.entry.delete(0, tk.END)
            return

        if not msg and not img_path:
            return

        display = f"📸 {msg}" if img_path else msg
        self._add_message(display, "user")

        self.entry.delete(0, tk.END)
        self.current_image[0] = None
        self.img_status.set("")

        self.send_btn.config(state=tk.DISABLED, text="…")

        threading.Thread(target=self._run_thread, args=(msg, img_path), daemon=True).start()

    def _restore_history(self):
        if self.model.history:
            self._add_message("Restoring Previous Session", "system")
            for m in self.model.history:
                role = "user" if m["role"] == "user" else "bot"
                content = " ".join(m["parts"])
                self._add_message(content, role)

    def run(self):
        self.root.mainloop()
