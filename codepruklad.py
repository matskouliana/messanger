import threading
from socket import socket, AF_INET, SOCK_STREAM
from customtkinter import *

# Загальні налаштування стилю
set_appearance_mode("Dark")
set_default_color_theme("blue")


class LoginWindow(CTk):
    def __init__(self):
        super().__init__()
        self.geometry('380x360')
        self.title('Вхід до чату')
        self.resizable(False, False)
        
        self.username = self.server_ip = self.server_port = None

        # Головний контейнер
        container = CTkFrame(self, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=30, pady=30)

        CTkLabel(container, text="💬 Месенджер", font=("Arial Bold", 22)).pack(pady=(0, 20))

        # Поля введення
        self.entry_name = self._create_entry(container, "Ваше ім'я...")
        self.entry_ip = self._create_entry(container, "IP-адреса", "localhost")
        
        self.entry_port = self._create_entry(container, "Порт", "8080")
        self.entry_port.bind("<Return>", lambda _: self.start_chat())

        CTkButton(
            container, text="Увійти в чат", width=300, height=42, 
            corner_radius=8, font=("Arial Bold", 14), command=self.start_chat
        ).pack(pady=(15, 0))

    def _create_entry(self, parent, placeholder, default=""):
        entry = CTkEntry(parent, placeholder_text=placeholder, width=300, height=42, corner_radius=8)
        if default:
            entry.insert(0, default)
        entry.pack(pady=8)
        return entry

    def start_chat(self):
        name, ip, port = self.entry_name.get().strip(), self.entry_ip.get().strip(), self.entry_port.get().strip()
        
        if name and ip and port.isdigit():
            self.username, self.server_ip, self.server_port = name, ip, int(port)
            self.destroy()
        else:
            # Підсвічування незаповнених полів червоним
            if not name: self.entry_name.configure(border_color="#ff5555")
            if not ip: self.entry_ip.configure(border_color="#ff5555")
            if not port.isdigit(): self.entry_port.configure(border_color="#ff5555")


class MainWindow(CTk):
    def __init__(self, username="Artem", server_ip="localhost", server_port=8080):
        super().__init__()
        self.geometry('750x500')
        self.minsize(550, 400)
        self.title(f"Chat Client — {username}")

        self.username, self.server_ip, self.server_port = username, server_ip, server_port
        self.is_show_menu = False

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ---- Бічне меню ----
        self.menu_frame = CTkFrame(self, width=50, corner_radius=0, fg_color=("#242424", "#181818"))
        self.menu_frame.grid(row=0, column=0, sticky="nsew")
        self.menu_frame.grid_propagate(False)

        CTkButton(
            self, text='⚙️', command=self.toggle_menu, width=38, height=38, 
            corner_radius=8, fg_color="transparent", hover_color=("#dbdbdb", "#2b2b2b")
        ).place(x=6, y=10)

        # ---- Права панель (чат) ----
        right_frame = CTkFrame(self, fg_color="transparent")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        self.chat_field = CTkScrollableFrame(right_frame, fg_color=("#f0f0f0", "#1a1a1a"), corner_radius=12)
        self.chat_field.grid(row=0, column=0, sticky="nsew", pady=(0, 12))

        # Панель введення повідомлення
        input_frame = CTkFrame(right_frame, fg_color="transparent")
        input_frame.grid(row=1, column=0, sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)

        self.message_entry = CTkEntry(input_frame, placeholder_text='Напишіть повідомлення...', height=45, corner_radius=10)
        self.message_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.message_entry.bind("<Return>", lambda _: self.send_message())

        CTkButton(
            input_frame, text='➤', width=50, height=45, corner_radius=10, 
            font=("Arial", 16), command=self.send_message
        ).grid(row=0, column=1)

        # Підключення до сокета
        self.connect_to_server()

    def connect_to_server(self):
        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.connect((self.server_ip, self.server_port))
            self.sock.send(f"TEXT@{self.username}@[SYSTEM] {self.username} приєднався(лась) до чату!\n".encode('utf-8'))
            threading.Thread(target=self.recv_message, daemon=True).start()
        except Exception as e:
            self.add_message(f"⚠️ Не вдалося підключитися до сервера: {e}")

    def toggle_menu(self):
        self.is_show_menu = not self.is_show_menu
        
        # Очищуємо старі елементи меню перед перебудовою
        for widget in self.menu_frame.winfo_children():
            if widget != getattr(self, 'menu_btn_ref', None):  # залишаємо кнопку на місці якщо треба, або просто чистимо всередині
                pass
        
        for widget in self.menu_frame.winfo_children():
            widget.destroy()

        if self.is_show_menu:
            self.menu_frame.configure(width=220)
            content = CTkFrame(self.menu_frame, fg_color="transparent")
            content.pack(fill="both", expand=True, padx=15, pady=60)

            CTkLabel(content, text='Налаштування профілю', font=("Arial Bold", 13)).pack(anchor="w", pady=(10, 5))
            
            self.new_name_entry = CTkEntry(content, placeholder_text="Новий нікнейм...", height=38, corner_radius=8)
            self.new_name_entry.pack(fill="x", pady=5)
            
            CTkButton(content, text="Зберегти", height=38, corner_radius=8, command=self.save_name).pack(fill="x", pady=10)
        else:
            self.menu_frame.configure(width=50)

    def save_name(self):
        if hasattr(self, 'new_name_entry'):
            new_name = self.new_name_entry.get().strip()
            if new_name:
                self.username = new_name
                self.title(f"Chat Client - {self.username}")
                self.add_message(f"✨ Ваш новий нікнейм: {self.username}")
                self.toggle_menu()

    def add_message(self, text):
        chat_w = self.chat_field.winfo_width()
        wrap = max(250, chat_w - 70) if chat_w > 1 else 450
        CTkLabel(self.chat_field, text=text, wraplength=wrap, justify="left", font=("Arial", 13), padx=12, pady=8).pack(anchor="w", padx=10, pady=6)

    def send_message(self):
        text = self.message_entry.get().strip()
        if text:
            self.add_message(f"{self.username}: {text}")
            try:
                self.sock.send(f"TEXT@{self.username}@{text}\n".encode('utf-8'))
            except Exception:
                pass
            self.message_entry.delete(0, 'end')

    def recv_message(self):
        while True:
            try:
                data = self.sock.recv(1024).decode('utf-8')
                if data:
                    self.add_message(data.strip())
            except Exception:
                break


if __name__ == "__main__":
    login_app = LoginWindow()
    login_app.mainloop()

    if login_app.username:
        app = MainWindow(login_app.username, login_app.server_ip, login_app.server_port)
        app.mainloop()