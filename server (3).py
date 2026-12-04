
import socket
import threading

from database_manager import ChatDatabase


HOST = "127.0.0.1"
PORT = 8080

clients = []
users = []
user_sessions = []

# جلوگیری از تغییر همزمان فهرست کاربران
clients_lock = threading.Lock()

db = ChatDatabase()


def send_message(conn, message):

    """ارسال یک پیام کامل به کلاینت"""

    conn.sendall((message + "\n").encode("utf-8"))


def broadcast(message, skip=None):

    """ارسال پیام عمومی به تمام کاربران آنلاین"""

    with clients_lock:
        current_clients = clients.copy()

    dead = []

    for client in current_clients:

        if client is skip:
            continue

        try:
            send_message(client, message)

        except OSError:
            dead.append(client)

    for client in dead:
        cleanup(client)


def cleanup(conn):

    """حذف اتصال قطع شده"""

    username = None

    with clients_lock:

        if conn not in clients:
            return

        for session in user_sessions[:]:

            if session[1] is conn:

                username = session[0]

                user_sessions.remove(session)

                if username in users:
                    users.remove(username)

                break

        clients.remove(conn)

    try:
        conn.close()
    except OSError:
        pass

    if username:
        print(username, "disconnected")
        broadcast(f"{username} left the chat")


def send_history(conn, username):

    """ارسال تاریخچه مجاز برای کاربر"""

    recent_msgs = db.get_messages_for_user(username)

    for sender, msg, receiver, timestamp in recent_msgs:

        if receiver is None:

            output = f"[{timestamp}] {sender}: {msg}"

        elif sender == username:

            output = (
                f"[Private to {receiver}] "
                f"[{timestamp}]: {msg}"
            )

        else:

            output = (
                f"[Private from {sender}] "
                f"[{timestamp}]: {msg}"
            )

        send_message(conn, output)


def receive_messages(conn, username):

    """دریافت پیام ها با جداکننده خط جدید"""

    buffer = ""

    try:

        while True:

            data = conn.recv(4096)

            if not data:
                break

            buffer += data.decode("utf-8")

            while "\n" in buffer:

                raw_message, buffer = buffer.split("\n", 1)

                raw_message = raw_message.strip()

                if not raw_message:
                    continue

                if raw_message == "exit":
                    return

                if raw_message == "users":

                    with clients_lock:
                        online_users = users.copy()

                    send_message(
                        conn,
                        "USERS|" + ",".join(online_users)
                    )

                    continue

                parts = raw_message.split("|", 4)

                if len(parts) != 5:
                    print("Invalid message:", raw_message)
                    continue

                msg_type, sender, receiver, message_text, timestamp = parts

                # پیام عمومی
                if msg_type == "PUBLIC":

                    db.save_message(
                        sender=username,
                        message=message_text
                    )

                    broadcast(
                      f"PUBLIC|{username}||{message_text}|{timestamp}"
)

                # پیام خصوصی
                elif msg_type == "PRIVATE":

                    if not receiver:
                        continue

                    db.save_message(
                        sender=username,
                        message=message_text,
                        receiver=receiver
                    )

                    receiver_conn = None

                    with clients_lock:

                        for name, client in user_sessions:

                            if name == receiver:
                                receiver_conn = client
                                break

                    if receiver_conn:

                        try:

                            send_message(
                                receiver_conn,
                                f"[Private from {username}] "
                                f"[{timestamp}]: {message_text}"
                            )

                        except OSError:
                            pass

                    # تایید برای فرستنده
                    send_message(
                        conn,
                        f"[Private to {receiver}] "
                        f"[{timestamp}]: {message_text}"
                    )

                    if receiver_conn is None:

                        send_message(
                            conn,
                            f"[Server] {receiver} is offline. "
                            "Message saved for later."
                        )

    except (OSError, UnicodeDecodeError) as e:

        print("Connection error:", e)

    finally:

      cleanup(conn)

def handle_client(conn, addr):

    """مدیریت اتصال یک کاربر"""

    username = None

    try:

        print("New connection:", addr)

        # دریافت نام کاربری تا پایان خط
        buffer = ""

        while "\n" not in buffer:

            data = conn.recv(1024)

            if not data:
                return

            buffer += data.decode("utf-8")

        username, extra = buffer.split("\n", 1)
        username = username.strip()

        if not username or "|" in username:
            return

        with clients_lock:

            if username in users:

                send_message(
                    conn,
                    "ERROR|Username already online"
                )

                return

            clients.append(conn)
            users.append(username)
            user_sessions.append([username, conn])

        print(username, "joined")

        # تاریخچه قبل از شروع دریافت پیام ها
        send_history(conn, username)

        # اطلاع ورود کاربر
        broadcast(
            f"{username} joined the chat",
            skip=conn
        )

        receive_messages(conn, username)

    except Exception as e:

        print("Client error:", e)

        cleanup(conn)
    finally:

        try:
            conn.close()
        except OSError:
            pass


# ---------------- MAIN SERVER ----------------

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((HOST, PORT))
    server.listen()

    print("Blush Chat Server is running...")
    print("Address:", HOST, PORT)

    try:

        while True:

            conn, addr = server.accept()

            thread = threading.Thread(
                target=handle_client,
                args=(conn, addr),
                daemon=True
            )

            thread.start()

    except KeyboardInterrupt:

        print("\nServer stopped.")
