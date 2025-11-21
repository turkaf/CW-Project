import tkinter as tk
import ttkbootstrap as ttkb
from ttkbootstrap.constants import *
import utils
import threading
import os

class ChatbotUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.style = ttkb.Style(theme='darkly')

        self.is_listening = False
        self.stop_event = threading.Event()

        self.configure_panel()
        self.create_widgets()

    def configure_panel(self):
        self.root.geometry("800x230")
        self.root.title("CWTech Assistant")
        self.root.resizable(False, False)

    def create_widgets(self):
        self.icon_mic_off = "🎤"
        self.icon_mic_on = "🔴"

        self.mic_button = ttkb.Button(
            self.root,
            text=self.icon_mic_off,
            bootstyle="primary",
            padding=20,
            width=20,
            command=self.toggle_listening
        )

        self.mic_button.place(relx=0.5, rely=0.5, anchor="center")

    
    def toggle_listening(self):
        if not self.is_listening:
            self.start_listening()
        else:
            self.stop_listening()


    def start_listening(self):
        self.is_listening = True
        self.stop_event.clear()

        self.mic_button.config(text=self.icon_mic_on, bootstyle="danger")

        thread = threading.Thread(target=self.listen_thread_func, daemon=True)
        thread.start()

    def stop_listening(self):
        self.stop_event.set()
        self.is_listening = False

        self.mic_button.config(text=self.icon_mic_off, bootstyle="primary")


    def listen_thread_func(self):
        print("Ses dinleme başladı...")

        text = utils.listen_from_customer(self.stop_event)

        if not text:
            print("Hiçbir şey algılanamadı.")
            utils.response_of_chatbot("Sizi anlayamadım, lütfen tekrar deneyin.")
            return

        print("Kullanıcı söyledi:", text)

        self.mic_button.config(state=DISABLED)

        response_text = utils.get_response_from_openai(text)
        print("🔵 ChatGPT yanıtı:", response_text)

        utils.response_of_chatbot(response_text)

        self.mic_button.config(state=NORMAL)

        print("Ses dinleme ve yanıt bitişi tamamlandı.")



def main():
    root = ttkb.Window()
    app = ChatbotUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()