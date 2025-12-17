

# 🎮 Quiz 1v1 — Real-Time Multiplayer Quiz Game

**FastAPI · SQLite · WebSockets · Vanilla JS**

A real-time **1v1 quiz battle platform** where two players compete head-to-head in the same room.
Built with **FastAPI**, **SQLite**, and **vanilla HTML/CSS/JavaScript**, using **WebSockets** for real-time gameplay.

---

## ✨ Key Highlights

* ⚡ Real-time 1v1 gameplay using WebSockets
* 🧠 Same questions for both players (fair play)
* ⏱️ Server-authoritative timer
* 🏆 Speed-based scoring system
* 🔌 Automatic disconnect handling
* 🗄️ SQLite database with SQLAlchemy ORM
* 🎨 Clean UI with zero frontend frameworks

---

## 🚀 Getting Started

### Prerequisites

* **Python 3.9+**
* **pip**

---

### 1️⃣ Clone / Open the Project

```bash
cd quiz-1v1-fastapi
```

---

### 2️⃣ Create a Virtual Environment (Recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

---

### 3️⃣ Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

---

### 4️⃣ Seed the Database

```bash
python seed_questions.py
```

Creates `quiz1v1.db` and inserts **25 sample quiz questions**.

---

### 5️⃣ Run the Server

```bash
python main.py
```

Server starts at:
👉 **[http://localhost:8000](http://localhost:8000)**

---

### 6️⃣ Play the Game

1. Open **[http://localhost:8000](http://localhost:8000)** in **two browser tabs**
2. **Tab 1:** Create Room → Enter name → Copy room code
3. **Tab 2:** Join Room → Enter name + room code
4. Game starts automatically when both players join 🎉

---

## 📁 Project Structure & Code Walkthrough

### 🧠 Backend (FastAPI / Python)

#### `requirements.txt`

Lists all backend dependencies:

* `fastapi` – API framework
* `uvicorn` – ASGI server
* `websockets` – Real-time communication
* `sqlalchemy` – ORM
* `aiosqlite` – Async SQLite driver
* `pydantic` – Data validation
* `python-dotenv` – Environment variables

