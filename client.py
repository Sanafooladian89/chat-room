
import socket
import threading
import time
import tkinter as tk
from tkinter import messagebox
from queue import Queue, Empty


# -------------------- تنظیمات اتصال --------------------

HOST = "127.0.0.1"
PORT = 8080

# -------------------- رنگ‌های برنامه --------------------

CREAM = "#FFF3E3"
LIGHT_CREAM = "#FFF9F0"
TEAL = "#176B68"
DARK_TEAL = "#124F50"
GOLD = "#C99B58"
PINK = "#E8A6A7"
DARK_PINK = "#98445D"
TEXT_COLOR = "#49332E"
LIGHT_TEXT = "#98766A"
WHITE = "#FFFFFF"
GREEN = "#65A86D"


# -------------------- متغیرهای اصلی --------------------

client = None
username = ""
connected = False
message_queue = Queue()
receive_thread = None


# -------------------- پنجره اصلی --------------------

root = tk.Tk()
root.title("Blush Chat | بلش چت")
root.geometry("1100x720")
root.minsize(850, 600)
root.configure(bg=CREAM)


# -------------------- ابزارهای ظاهری --------------------

def make_button(parent, text, command, bg=TEAL,
                fg=WHITE, width=None):

    return tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=GOLD,
        activeforeground=WHITE,
        relief="flat",
        bd=0,
        cursor="hand2",
        font=("Tahoma", 10, "bold"),
        padx=15,
        pady=9,
        width=width
    )


def add_decoration(canvas, width, height):
    """نقوش ساده الهام‌گرفته از کاشی‌کاری ایرانی."""

    canvas.create_rectangle(
        0, 0, width, height,
        fill=CREAM,
        outline=""
    )

    # گل‌های تزئینی گوشه‌ها
    for x, y in [(25, 25), (width - 25, 25),
                 (25, height - 25), (width - 25, height - 25)]:

        for angle in range(0, 360, 60):
            import math
            rad = math.radians(angle)

            px = x + 10 * math.cos(rad)
            py = y + 10 * math.sin(rad)

            canvas.create_oval(
                px - 5, py - 5,
                px + 5, py + 5,
                fill=PINK,
                outline=GOLD
            )

        canvas.create_oval(
            x - 5, y - 5,
            x + 5, y + 5,
            fill=GOLD,
            outline=""
        )


# -------------------- صفحه ورود --------------------

login_frame = tk.Frame(root, bg=CREAM)

def show_login():

    login_frame.pack(fill="both", expand=True)

    decoration = tk.Canvas(
        login_frame,
        height=115,
        bg=TEAL,
        highlightthickness=0
    )
    decoration.pack(fill="x")

    decoration.create_text(
        550, 35,
        text="✿  Blush Chat  ✿",
        fill=WHITE,
        font=("Georgia", 28, "bold")
    )

    decoration.create_text(
        550, 80,
        text="گفت‌وگویی به لطافت گل‌ها",
        fill="#F8DDBB",
        font=("Tahoma", 12)
    )

    card = tk.Frame(
        login_frame,
        bg=LIGHT_CREAM,
        highlightbackground=GOLD,
        highlightthickness=2
    )
    card.place(relx=0.5, rely=0.57, anchor="center",
               width=390, height=330)

    tk.Label(
        card,
        text="خوش آمدی 🌷",
        bg=LIGHT_CREAM,
        fg=DARK_TEAL,
        font=("Tahoma", 20, "bold")
    ).pack(pady=(35, 10))

    tk.Label(
        card,
        text="برای ورود، نام کاربری خود را بنویس",
        bg=LIGHT_CREAM,
        fg=LIGHT_TEXT,
        font=("Tahoma", 10)
    ).pack(pady=8)

    username_entry = tk.Entry(
        card,
        font=("Tahoma", 13),
        justify="center",
        bg=WHITE,
        fg=TEXT_COLOR,
        relief="flat",
        highlightthickness=1,
        highlightbackground=GOLD,
        highlightcolor=TEAL
    )
    username_entry.pack(
        padx=45,
        fill="x",
        ipady=12,
        pady=15
    )
    username_entry.focus()

    def login():

        global client, username, connected, receive_thread

        name = username_entry.get().strip()

        if not name:
            messagebox.showwarning(
                "نام کاربری",
                "لطفاً نام کاربری خود را وارد کن."
            )
            return

        try:
            new_client = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            new_client.connect((HOST, PORT))

            # سرور نام کاربری را با پایان خط دریافت می‌کند.
            new_client.sendall((name + "\n").encode("utf-8"))

            client = new_client
            username = name
            connected = True

            login_frame.pack_forget()
            show_chat()
            
            root.after(100, process_queue)

            receive_thread = threading.Thread(
                target=receive_messages,
                daemon=True
            )
            receive_thread.start()

        except OSError as error:

            messagebox.showerror(
                "خطای اتصال",
                f"اتصال به سرور برقرار نشد.\n\n{error}"
            )

    make_button(
        card,
        "ورود به چت  ✿",
        login,
        bg=DARK_PINK,
        width=18
    ).pack(pady=15)

    username_entry.bind("<Return>", lambda event: login())


# -------------------- دریافت پیام‌ها --------------------

def receive_messages():

    buffer = ""

    while connected:

        try:
            data = client.recv(4096)

            if not data:
                message_queue.put(("disconnect", "اتصال از سرور قطع شد."))
                break

            buffer += data.decode("utf-8")

            while "\n" in buffer:

                message, buffer = buffer.split("\n", 1)

                if message.strip():
                    message_queue.put(("message", message.strip()))

        except OSError:
            break

    message_queue.put(("disconnect", "ارتباط با سرور پایان یافت."))


# -------------------- صفحه اصلی چت --------------------

chat_frame = None
chat_text = None
message_entry = None
status_label = None



def show_chat():

    global chat_frame, chat_text, message_entry, status_label

    chat_frame = tk.Frame(root, bg=CREAM)
    chat_frame.pack(fill="both", expand=True)

    # سربرگ
    header = tk.Frame(
        chat_frame,
        bg=TEAL,
        height=95
    )
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(
        header,
        text="✿  Blush Chat",
        bg=TEAL,
        fg=WHITE,
        font=("Georgia", 25, "bold")
    ).pack(pady=(12, 0))

    tk.Label(
        header,
        text="با هم، بهتر... ♡",
        bg=TEAL,
        fg="#F7DDB8",
        font=("Tahoma", 10)
    ).pack()

    # بخش اصلی
    body = tk.Frame(chat_frame, bg=CREAM)
    body.pack(fill="both", expand=True, padx=15, pady=15)

    # ستون کناری
    sidebar = tk.Frame(
        body,
        bg=LIGHT_CREAM,
        width=190,
        highlightbackground=GOLD,
        highlightthickness=1
    )
    sidebar.pack(side="left", fill="y", padx=(0, 12))
    sidebar.pack_propagate(False)

    tk.Label(
        sidebar,
        text="🌸",
        bg=LIGHT_CREAM,
        fg=DARK_PINK,
        font=("Tahoma", 34)
    ).pack(pady=(25, 5))

    tk.Label(
        sidebar,
        text=username,
        bg=LIGHT_CREAM,
        fg=DARK_TEAL,
        font=("Tahoma", 13, "bold")
    ).pack(pady=5)

    status_label = tk.Label(
        sidebar,
        text="● آنلاین",
        bg=LIGHT_CREAM,
        fg=GREEN,
        font=("Tahoma", 10)
    )
    status_label.pack(pady=5)

    tk.Label(
        sidebar,
        text="━━━━━━━━━━━━",
        bg=LIGHT_CREAM,
        fg=GOLD
    ).pack(pady=15)

    make_button(
        sidebar,
        "گفت‌وگوها",
        lambda: None,
        bg=DARK_PINK
    ).pack(fill="x", padx=12, pady=5)

    make_button(
        sidebar,
        "کاربران آنلاین",
        request_users,
        bg=TEAL
    ).pack(fill="x", padx=12, pady=5)

    make_button(
        sidebar,
        "خروج از حساب",
        disconnect,
        bg="#9D6B65"
    ).pack(fill="x", padx=12, pady=5)

    tk.Label(
        sidebar,
        text="✿  کاشی و گل  ✿",
        bg=LIGHT_CREAM,
        fg=GOLD,
        font=("Tahoma", 10)
    ).pack(side="bottom", pady=20)

    # بخش گفت‌وگو
    conversation = tk.Frame(
        body,
        bg=LIGHT_CREAM,
        highlightbackground=GOLD,
        highlightthickness=1
    )
    conversation.pack(side="left", fill="both", expand=True)

    # سربرگ گفت‌وگو
    conversation_header = tk.Frame(
        conversation,
        bg="#F6E5D2",
        height=65
    )
    conversation_header.pack(side="top", fill="x")
    conversation_header.pack_propagate(False)

    tk.Label(
        conversation_header,
        text="گروه گفت‌وگو  🌷",
        bg="#F6E5D2",
        fg=DARK_TEAL,
        font=("Tahoma", 14, "bold")
    ).pack(side="right", padx=20, pady=17)

    # کادر نوشتن پیام - همیشه پایین پنجره
    composer = tk.Frame(
        conversation,
        bg="#F6E5D2",
        height=75
    )
    composer.pack(side="bottom", fill="x")
    composer.pack_propagate(False)

    message_entry = tk.Entry(
        composer,
        bg=WHITE,
        fg=TEXT_COLOR,
        font=("Tahoma", 11),
        relief="flat",
        justify="right"
    )
    message_entry.pack(
        side="right",
        fill="both",
        expand=True,
        padx=(12, 5),
        pady=15
    )

    message_entry.insert(0, "پیامت را بنویس...")

    message_entry.bind(
        "<FocusIn>",
        lambda event: clear_placeholder()
    )

    message_entry.bind(
        "<Return>",
        lambda event: send_message()
    )

    make_button(
        composer,
        "ارسال  ➤",
        send_message,
        bg=DARK_PINK
    ).pack(side="left", padx=10, pady=14)

    # محل نمایش پیام‌ها
    messages_area = tk.Frame(
        conversation,
        bg=LIGHT_CREAM
    )
    messages_area.pack(
        side="top",
        fill="both",
        expand=True,
        padx=12,
        pady=10
    )

    scrollbar = tk.Scrollbar(messages_area)
    scrollbar.pack(side="right", fill="y")

    chat_text = tk.Text(
        messages_area,
        bg=LIGHT_CREAM,
        fg=TEXT_COLOR,
        font=("Tahoma", 11),
        wrap="word",
        relief="flat",
        padx=15,
        pady=15,
        state="disabled",
        yscrollcommand=scrollbar.set
    )
    chat_text.pack(fill="both", expand=True)

    scrollbar.config(command=chat_text.yview)


    # تنظیم ظاهر پیام‌های خودمان
    chat_text.tag_configure(
        "own",
        foreground=DARK_PINK,
        background="#F9DFDF",
        justify="right",
        font=("Tahoma", 15, "bold"),
        spacing1=7,
        spacing3=7,
        lmargin1=15,
        rmargin=15
    )

    # تنظیم ظاهر پیام دیگران
    chat_text.tag_configure(
        "other",
        foreground=DARK_TEAL,
        background="#E1F0EB",
        justify="left",
        font=("Tahoma", 15,"bold" ),
        spacing1=7,
        spacing3=7,
        lmargin1=15,
        rmargin=15
    )

    # تنظیم ظاهر پیام‌های سیستمی
    chat_text.tag_configure(
        "system",
        foreground=GOLD,
        justify="center",
        font=("Tahoma", 12),
        spacing1=8,
        spacing3=8
    )




# -------------------- کادر پیام --------------------

def clear_placeholder():

    if message_entry.get() == "پیامت را بنویس...":
        message_entry.delete(0, "end")


# -------------------- نمایش پیام --------------------

def display_message(message):

    chat_text.config(state="normal")

    if message.startswith("PUBLIC|") or message.startswith("PRIVATE|"):

        parts = message.split("|", 4)

        if len(parts) == 5:

            message_type, sender, receiver, text, timestamp = parts

            if sender == username:
                tag = "own"
            else:
                tag = "other"

            if message_type == "PRIVATE":
                label = f"🔒 خصوصی | {sender}"
            else:
                label = sender

            chat_text.insert(
       "end",
        f"✿  {label}\n{text}\n{timestamp}\n\n",
        tag
)

        else:
            chat_text.insert("end", message + "\n\n", "other")

    elif message.startswith("[Private from "):
            chat_text.insert("end", f"🔒  {message}\n\n", "other")

    elif message.startswith("[Private to "):
        chat_text.insert("end", f"🔒  {message}\n\n", "own")

    else:
      chat_text.insert("end", f"✿  {message}\n\n", "system") 

    chat_text.config(state="disabled")
    chat_text.see("end")


# -------------------- ارسال پیام --------------------

def send_message():

    if not connected:
        return

    text = message_entry.get().strip()

    if not text or text == "پیامت را بنویس...":
        return

    if text.lower() == "exit":
        disconnect()
        return

    if text.lower() == "users":
        request_users()
        message_entry.delete(0, "end")
        return

    current_time = time.strftime("%H:%M:%S")

    # پیام خصوصی با @
    if text.startswith("@"):

        parts = text.split(" ", 1)

        receiver = parts[0][1:]
        private_text = parts[1] if len(parts) > 1 else ""

        if not receiver or not private_text:
            messagebox.showwarning(
                "پیام خصوصی",
                "برای پیام خصوصی بنویس:\n@sara سلام"
            )
            return

        msg = (
            f"PRIVATE|{username}|{receiver}|"
            f"{private_text}|{current_time}\n"
        )

    else:

        msg = (
            f"PUBLIC|{username}||"
            f"{text}|{current_time}\n"
        )

    try:
        client.sendall(msg.encode("utf-8"))
        message_entry.delete(0, "end")

    except OSError:
        messagebox.showerror(
            "خطا",
            "ارسال پیام انجام نشد."
        )


# -------------------- درخواست کاربران آنلاین --------------------

def request_users():

    if not connected:
        return

    try:
        client.sendall("users\n".encode("utf-8"))

    except OSError:
        messagebox.showerror(
            "خطا",
            "دریافت کاربران آنلاین ممکن نیست."
        )


# -------------------- پردازش پیام‌های دریافتی --------------------

def process_queue():

    global connected

    try:

        while True:

            kind, content = message_queue.get_nowait()

            if kind == "message":
                display_message(content)

            elif kind == "disconnect":

                if connected:
                    connected = False
                    status_label.config(
                        text="● آفلاین",
                        fg=DARK_PINK
                    )
                    display_message(content)

    except Empty:
        pass

    if root.winfo_exists():
        root.after(100, process_queue)


# -------------------- خروج از برنامه --------------------

def disconnect():

    global connected

    if connected:

        connected = False

        try:
            client.sendall("exit\n".encode("utf-8"))
        except OSError:
            pass

        try:
            client.close()
        except OSError:
            pass

    root.destroy()


def on_close():

    disconnect()


# -------------------- اجرای برنامه --------------------

root.protocol("WM_DELETE_WINDOW", on_close)

show_login()

root.mainloop()

