
from customtkinter import *
from PIL import Image
import threading
from socket import *
from datetime import datetime

set_appearance_mode("dark")
set_default_color_theme("blue")

SERVER_HOST = "5.tcp.eu.ngrok.io"
SERVER_PORT = 26912


class MainWindow(CTk):
    def __init__(self):
        super().__init__()

        self.title("LogiTalk")
        self.geometry("850x550")
        self.minsize(600, 400)
        self.configure(fg_color="#171126")

        self.username = "користувач"
        self.is_registered = False
        self.sock = None
        self.send_lock = threading.Lock()

        self.is_show_menu = False
        self.menu_width = 0
        self.menu_target = 0
        self.animating = False

        self.registration_frame = CTkFrame(
            self,
            fg_color="#251A3D",
            corner_radius=20,
            width=350,
            height=350
        )
        self.registration_frame.place(relx=0.5, rely=0.5, anchor="center")

        CTkLabel(
            self.registration_frame,
            text="logitalk",
            font=("Sans", 32, "bold"),
            text_color="#C4A1FF"
        ).pack(pady=(35, 5))

        CTkLabel(
            self.registration_frame,
            text="дарова",
            font=("Sans", 14),
            text_color="#D8C8F0"
        ).pack(pady=5)

        CTkLabel(
            self.registration_frame,
            text="введіть своє ім'я",
            font=("Sans", 13),
            text_color="white"
        ).pack(pady=(30, 10))

        self.registration_entry = CTkEntry(
            self.registration_frame,
            placeholder_text="ваше ім'я...",
            width=290,
            height=42,
            corner_radius=5,
            fg_color="#35264F",
            border_color="#7655A8",
            text_color="white"
        )
        self.registration_entry.pack(padx=30, pady=5, fill="x")
        self.registration_entry.bind(
            "<Return>",
            lambda event: self.register()
        )

        self.error_label = CTkLabel(
            self.registration_frame,
            text="",
            text_color="#FF5555",
            font=("Sans", 12)
        )
        self.error_label.pack(pady=5)

        CTkButton(
            self.registration_frame,
            text="падключіца",
            width=250,
            height=42,
            corner_radius=12,
            fg_color="#8052C7",
            hover_color="#9B6CE0",
            font=("Sans", 14, "bold"),
            command=self.register
        ).pack(pady=15)

        self.menu_frame = CTkFrame(
            self,
            width=0,
            fg_color="#251A3D",
            corner_radius=0
        )
        self.menu_frame.place(x=0, y=0)
        self.menu_frame.pack_propagate(False)

        self.setting_icon = CTkImage(
            light_image=Image.open("setting.png"),
            dark_image=Image.open("setting.png"),
            size=(35, 35)
        )

        self.btn = CTkButton(
            self,
            text="",
            image=self.setting_icon,
            width=45,
            height=45,
            fg_color="transparent",
            hover_color="#35264F",
            corner_radius=10,
            command=self.toggle_show_menu
        )

        self.title_label = CTkLabel(
            self,
            text="logitalk",
            font=("Sans", 25, "bold"),
            text_color="#C4A1FF"
        )

        self.status = CTkLabel(
            self,
            text="відключено",
            font=("Sans", 12),
            text_color="#FF5555"
        )

        self.chat_field = CTkScrollableFrame(
            self,
            fg_color="#251A3D",
            corner_radius=15
        )

        self.message_entry = CTkEntry(
            self,
            placeholder_text="напиши повідомлення",
            height=45,
            corner_radius=15,
            fg_color="#35264F",
            border_color="#7655A8",
            text_color="white",
            placeholder_text_color="#B49ACF",
            font=("Segoe UI", 14)
        )

        self.message_entry.bind(
            "<Return>",
            lambda event: self.send_message()
        )

        self.send_icon = CTkImage(
            light_image=Image.open("send.png"),
            dark_image=Image.open("send.png"),
            size=(30, 30)
        )

        self.send_button = CTkButton(
            self,
            text="",
            image=self.send_icon,
            width=55,
            height=45,
            corner_radius=0,
            fg_color="#171126",
            hover_color="#171126",
            border_width=0,
            command=self.send_message
        )

        self.protocol("WM_DELETE_WINDOW", self.exit_app)

    def register(self):
        username = self.registration_entry.get().strip()

        if not username:
            self.error_label.configure(text="введіть своє ім'я")
            return

        self.username = username
        self.error_label.configure(text="підключення...")

        try:
            self.sock = socket(AF_INET, SOCK_STREAM)
            self.sock.settimeout(10)
            self.sock.connect((SERVER_HOST, SERVER_PORT))
            self.sock.settimeout(None)

            self.sock.sendall(
                f"JOIN@{self.username}\n".encode("utf-8")
            )

        except Exception as e:
            self.error_label.configure(
                text="не вдалося підключитися до сервера"
            )
            print("помилка підключення:", e)

            if self.sock:
                self.sock.close()

            self.sock = None
            return

        self.is_registered = True
        self.registration_frame.place_forget()

        self.show_chat()

        self.status.configure(
            text=f"{self.username} • онлайн",
            text_color="#20D65A"
        )

        self.add_message("підключено до сервера!")

        threading.Thread(
            target=self.recv_message,
            args=(self.sock,),
            daemon=True
        ).start()

    def show_chat(self):
        self.btn.place(x=10, y=10)
        self.title_label.place(relx=0.5, y=30, anchor="center")
        self.status.place(relx=1, x=-20, y=30, anchor="e")
        self.adaptive_ui()

    def toggle_show_menu(self):
        if not self.is_registered or self.animating:
            return

        self.is_show_menu = not self.is_show_menu
        self.animating = True

        if self.is_show_menu:
            self.create_menu()
            self.menu_target = 200
        else:
            self.menu_target = 0

        self.show_menu()

    def create_menu(self):
        for widget in self.menu_frame.winfo_children():
            widget.destroy()

        CTkLabel(
            self.menu_frame,
            text="налаштування",
            font=("Sans", 17, "bold"),
            text_color="#C4A1FF"
        ).pack(pady=(75, 25))

        CTkLabel(
            self.menu_frame,
            text="памінять своє ім'я",
            font=("Sans", 13),
            text_color="#D8C8F0"
        ).pack(pady=5)

        self.name_entry = CTkEntry(
            self.menu_frame,
            placeholder_text="Ім'я",
            width=165,
            height=38,
            corner_radius=10,
            fg_color="#35264F",
            border_color="#7655A8"
        )
        self.name_entry.pack(pady=5)
        self.name_entry.insert(0, self.username)

        CTkButton(
            self.menu_frame,
            text="зберегти",
            width=165,
            fg_color="#8052C7",
            hover_color="#9B6CE0",
            font=("Sans", 13, "bold"),
            command=self.save_name
        ).pack(pady=10)

        CTkButton(
            self.menu_frame,
            text="очистити чат",
            width=165,
            fg_color="#A34B85",
            hover_color="#C05B9D",
            font=("Sans", 13, "bold"),
            command=self.clear_chat
        ).pack(pady=5)

        CTkButton(
            self.menu_frame,
            text="вийти",
            width=80,
            height=28,
            corner_radius=8,
            fg_color="#B83232",
            hover_color="#E04444",
            font=("Sans", 11, "bold"),
            command=self.exit_app
        ).pack(pady=(25, 5))

    def save_name(self):
        new_name = self.name_entry.get().strip()

        if new_name:
            self.username = new_name

            self.status.configure(
                text=f"{self.username} • онлайн"
            )

            self.add_message(
                f"тепер твоє ім'я: {self.username}"
            )

    def clear_chat(self):
        for widget in self.chat_field.winfo_children():
            widget.destroy()

    def exit_app(self):
        self.is_registered = False

        if self.sock:
            try:
                self.sock.shutdown(SHUT_RDWR)
                self.sock.close()
            except:
                pass

            self.sock = None

        self.destroy()

    def show_menu(self):
        if self.menu_width < self.menu_target:
            self.menu_width = min(
                self.menu_width + 10,
                self.menu_target
            )

        elif self.menu_width > self.menu_target:
            self.menu_width = max(
                self.menu_width - 10,
                self.menu_target
            )

        self.menu_frame.configure(width=self.menu_width)
        self.update_ui()

        if self.menu_width != self.menu_target:
            self.after(10, self.show_menu)
        else:
            self.animating = False

            if not self.is_show_menu:
                for widget in self.menu_frame.winfo_children():
                    widget.destroy()

    def send_message(self):
        message = self.message_entry.get().strip()

        if not message:
            return

        if not self.sock or not self.is_registered:
            self.add_message("немає підключення до сервера!")
            return

        try:
            data = f"TEXT@{self.username}@{message}\n"

            with self.send_lock:
                self.sock.sendall(data.encode("utf-8"))

            current_time = datetime.now().strftime("%H:%M")

            self.add_message(
                f"ви • {current_time}\n{message}"
            )

            self.message_entry.delete(0, "end")

            print("відправлено:", data.strip())

        except Exception as e:
            self.add_message("помилка відправлення повідомлення!")
            print("помилка:", e)

    def recv_message(self, current_socket):
        buffer = b""

        while True:
            try:
                chunk = current_socket.recv(4096)

                if not chunk:
                    break

                buffer += chunk

                while b"\n" in buffer:
                    line, buffer = buffer.split(b"\n", 1)
                    message = line.decode("utf-8").strip()

                    if message:
                        self.after(
                            0,
                            self.handle_line,
                            message
                        )

            except Exception as e:
                print("помилка отримання:", e)
                break

        self.after(
            0,
            self.connection_lost,
            current_socket
        )

    def connection_lost(self, current_socket):
        if self.sock is current_socket:
            self.sock = None
            self.is_registered = False

            self.status.configure(
                text=f"{self.username} • офлайн",
                text_color="#FF5555"
            )

            self.add_message(
                "з'єднання із сервером втрачено!"
            )

    def handle_line(self, line):
        if not line:
            return

        parts = line.split("@", 2)

        if parts[0] == "TEXT" and len(parts) == 3:
            author = parts[1]
            message = parts[2]

            current_time = datetime.now().strftime("%H:%M")

            self.add_message(
                f"{author} • {current_time}\n{message}"
            )

        elif parts[0] == "IMAGE" and len(parts) == 3:
            self.add_message(
                f"{parts[1]} надіслав зображення: {parts[2]}"
            )

        elif parts[0] == "JOIN" and len(parts) >= 2:
            self.add_message(
                f"{parts[1]} приєднався до чату"
            )

        elif parts[0] == "LEAVE" and len(parts) >= 2:
            self.add_message(
                f"{parts[1]} покинув чат"
            )

        else:
            self.add_message(line)

    def add_message(self, text):
        frame = CTkFrame(
            self.chat_field,
            fg_color="#49316F",
            corner_radius=12
        )
        frame.pack(fill="x", padx=5, pady=6)

        CTkLabel(
            frame,
            text=text,
            font=("Segoe UI", 14),
            text_color="#F5EEFF",
            wraplength=550,
            justify="left"
        ).pack(anchor="w", padx=12, pady=8)

        self.chat_field._parent_canvas.yview_moveto(1)

    def update_ui(self):
        if not self.is_registered:
            return

        width = self.winfo_width()
        height = self.winfo_height()

        self.menu_frame.configure(height=height)

        self.chat_field.place(
            x=self.menu_width + 20,
            y=65
        )

        self.chat_field.configure(
            width=max(100, width - self.menu_width - 40),
            height=max(100, height - 145)
        )

        self.message_entry.place(
            x=self.menu_width + 20,
            y=height - 65
        )

        self.message_entry.configure(
            width=max(100, width - self.menu_width - 105)
        )

        self.send_button.place(
            x=width - 75,
            y=height - 65
        )

    def adaptive_ui(self):
        if self.is_registered:
            self.update_ui()
            self.after(100, self.adaptive_ui)


win = MainWindow()
win.mainloop()
#ВАСАП