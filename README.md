# 💬 Blush Chat

<p align="center">
A desktop client-server chat application built with Python, Socket Programming, Tkinter, and SQLite.
</p>

---

## 📖 Overview

Blush Chat is a desktop-based real-time messaging application that follows a client-server architecture. It enables multiple users to communicate over a local network using socket programming while providing a clean graphical interface built with Tkinter.

The application stores chat messages in an SQLite database, allowing efficient message management and future extensibility.

---

## ✨ Features

- Real-time messaging
- Multi-client communication
- Client-Server architecture
- Modern graphical user interface (Tkinter)
- Thread-based networking
- SQLite database integration
- Broadcast messaging
- Message persistence
- Lightweight and easy to run

---

## 🛠 Built With

- Python 3
- Socket Programming
- Tkinter
- SQLite3
- Threading
- Queue

---

## 📁 Project Structure

```
chat-room/
│
├── client.py              # GUI client application
├── server (3).py          # Chat server
├── database_manager.py    # Database operations
├── chat_room_v4.db        # SQLite database
└── README.md
```

---

## 🏗 System Architecture

```
              +-------------------+
              |      Server       |
              | Socket Listener   |
              +---------+---------+
                        |
         +--------------+--------------+
         |                             |
+--------+--------+          +---------+--------+
|     Client      |          |      Client      |
| Tkinter GUI     |          | Tkinter GUI      |
+--------+--------+          +---------+--------+
         \                             /
          \                           /
           +-------------------------+
           |     SQLite Database     |
           +-------------------------+
```

---

## 🚀 Getting Started

### Clone the repository

```bash
git clone https://github.com/Sanafooladian89/chat-room.git
```

### Enter the project directory

```bash
cd chat-room
```

### Start the server

```bash
python "server (3).py"
```

### Run the client

```bash
python client.py
```

---

## 💾 Database

The project uses **SQLite** for storing chat messages.

Database file:

```
chat_room_v4.db
```

Current message schema:

| Field | Type |
|------|------|
| id | INTEGER |
| sender | TEXT |
| message | TEXT |
| receiver | TEXT |
| timestamp | TEXT |

---

## ⚙️ How It Works

1. The server starts and waits for incoming connections.
2. Clients connect using TCP sockets.
3. Users send messages through the graphical interface.
4. The server receives and broadcasts messages.
5. Messages are stored in the SQLite database.
6. Connected users receive updates in real time.

---

## 📌 Main Components

### client.py

- User interface
- Socket connection
- Message sending
- Message receiving
- Connection management

### server (3).py

- Accepts client connections
- Handles user sessions
- Broadcasts messages
- Manages active users
- Coordinates communication

### database_manager.py

- Database initialization
- Message storage
- Database queries

---

## 🔮 Future Improvements

- Private messaging
- User authentication
- Password encryption
- File sharing
- Image sharing
- Emoji support
- Chat rooms
- Online status
- Message history search
- Voice messaging
- End-to-end encryption

---

## 👩‍💻 Author

**Sana Fooladian**

GitHub:
https://github.com/Sanafooladian89

---

## 📄 License

This project was developed for educational purposes and learning network programming concepts using Python.

---
