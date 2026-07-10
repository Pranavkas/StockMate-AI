Here’s a **professional all-in-one README.md** format with a cleaner architecture design, modern styling, better recruiter appeal, and easy copy-paste structure for your GitHub project. Based on your uploaded README content. 

````markdown
# 🚀 StockMate AI  
### AI-Powered Portfolio Assistant for Smart Investors

<p align="center">

![Python](https://img.shields.io/badge/Python-3.11+-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green?style=for-the-badge&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red?style=for-the-badge&logo=streamlit)
![MySQL](https://img.shields.io/badge/MySQL-Database-orange?style=for-the-badge&logo=mysql)
![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)

</p>

---

# 📌 Overview

**StockMate AI** is an intelligent AI-powered portfolio management assistant that helps investors:

- 📊 Track portfolio performance
- 📈 Monitor live stock prices
- 🤖 Chat with AI about investments
- 💼 Manage holdings & profit/loss
- 🔄 Automatically switch between AI providers during failures

The system combines:
- **FastAPI Backend**
- **Streamlit Frontend**
- **MySQL Database**
- **Groq + Gemini AI**
- **Yahoo Finance APIs**

to deliver a modern AI investment dashboard.

---

# ✨ Features

| Feature | Description |
|----------|-------------|
| 🤖 AI Investment Chat | Ask portfolio questions using LLM |
| 📊 Real-Time Stock Data | Fetch live market prices |
| 📈 Portfolio Analytics | Profit/Loss visualization |
| 💼 Holdings Management | Add & manage stocks |
| 🔄 AI Failover System | Groq → Gemini → Fallback |
| ⚡ Streaming Responses | Real-time AI response streaming |
| 📉 Performance Dashboard | Portfolio charts & metrics |
| 🧪 Unit Testing | Mock-based API testing |

---

# 🛠️ Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | MySQL |
| AI Providers | Groq + Gemini |
| Stock APIs | Yahoo Finance |
| Testing | Pytest |
| Language | Python 3.11 |

---

# 🏗️ Professional System Architecture

```text
                                         ┌────────────────────┐
                                         │      USER UI       │
                                         │   Web Browser      │
                                         └─────────┬──────────┘
                                                   │
                                                   ▼
                              ┌──────────────────────────────────┐
                              │      STREAMLIT FRONTEND          │
                              │         app.py (8501)            │
                              └────────────────┬─────────────────┘
                                               │ REST API Calls
                                               ▼
                    ┌─────────────────────────────────────────────────────┐
                    │                FASTAPI BACKEND                     │
                    │                 main.py (8000)                     │
                    └───────────────┬─────────────────┬──────────────────┘
                                    │                 │
                                    ▼                 ▼
                    ┌─────────────────────┐   ┌─────────────────────────┐
                    │   MySQL Database    │   │   AI Agent Controller   │
                    │     Portfolio DB    │   │ dual_provider_agent.py  │
                    └─────────────────────┘   └─────────────┬───────────┘
                                                            │
                            ┌───────────────────────────────┼──────────────────────────────┐
                            │                               │                              │
                            ▼                               ▼                              ▼
                  ┌────────────────┐             ┌────────────────┐             ┌────────────────┐
                  │   GROQ LLM     │             │  GEMINI LLM    │             │  FALLBACK AI   │
                  │   Primary AI   │──────────▶  │   Backup AI    │──────────▶  │ Static Reply   │
                  └────────────────┘  Failover   └────────────────┘  Failover   └────────────────┘


                                      ┌─────────────────────────┐
                                      │ Yahoo Finance Service   │
                                      │   Live Stock Prices     │
                                      └─────────────────────────┘
````

---

# 📂 Project Structure

```bash
StockMate-AI/
│
├── src/
│   ├── main.py
│   ├── database.py
│   ├── stock_service.py
│   ├── dual_provider_agent.py
│   ├── gemini_agent.py
│   └── __init__.py
│
├── tests/
│   ├── test_agent.py
│   └── __init__.py
│
├── web_ui/
│   └── app.py
│
├── requirements.txt
├── .env.example
├── README.md
└── .gitignore
```

---

# ⚙️ Installation Guide

## 1️⃣ Clone Repository

```bash
git clone https://github.com/Pranavkas/StockMate-AI.git
cd StockMate-AI
```

---

## 2️⃣ Create Virtual Environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / Mac

```bash
python3 -m venv venv
source venv/bin/activate
```

---

## 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 4️⃣ Configure Environment Variables

Create `.env`

```env
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=stockmate_db

GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key

DEBUG=true
PORT=8000
```

---

# 🗄️ Database Setup

```sql
CREATE DATABASE stockmate_db;

USE stockmate_db;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE
);

CREATE TABLE portfolios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    name VARCHAR(100),
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE holdings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    portfolio_id INT,
    symbol VARCHAR(10),
    shares DECIMAL(15,4),
    buy_price DECIMAL(15,2),
    buy_date DATE,
    FOREIGN KEY (portfolio_id) REFERENCES portfolios(id)
);
```

---

# ▶️ Running The Application

## Start Backend

```bash
uvicorn src.main:app --reload --port 8000
```

---

## Start Frontend

```bash
streamlit run app.py
```

---

# 🌐 Access URLs

| Service      | URL                                                                |
| ------------ | ------------------------------------------------------------------ |
| Frontend     | [http://localhost:8501](http://localhost:8501)                     |
| Backend API  | [http://localhost:8000](http://localhost:8000)                     |
| Swagger Docs | [http://localhost:8000/docs](http://localhost:8000/docs)           |
| AI Status    | [http://localhost:8000/ai/status](http://localhost:8000/ai/status) |

---

# 📡 API Endpoints

| Method | Endpoint                        | Description        |
| ------ | ------------------------------- | ------------------ |
| GET    | `/health`                       | Health Check       |
| GET    | `/portfolio/{user_id}`          | Fetch Portfolio    |
| POST   | `/portfolio/{user_id}/holdings` | Add Holding        |
| POST   | `/chat/stream`                  | AI Chat            |
| GET    | `/price/{symbol}`               | Live Stock Price   |
| GET    | `/ai/status`                    | AI Provider Status |

---

# 🧪 Run Tests

```bash
pytest tests/ -v
```

---

# 🔄 AI Failover Flow

```text
User Query
    │
    ▼
Groq AI (Primary)
    │
    ├── Success → Response Returned
    │
    └── Failure
            │
            ▼
      Gemini AI (Backup)
            │
            ├── Success → Response Returned
            │
            └── Failure
                    │
                    ▼
            Static Fallback Response
```

---

# 📊 Example Workflow

```text
1. User Opens Dashboard
2. Streamlit Sends Request
3. FastAPI Processes Request
4. AI Agent Generates Response
5. Stock Data Pulled from Yahoo Finance
6. Portfolio Data Stored in MySQL
7. Final Result Displayed to User
```

---

# 🚨 Common Errors & Fixes

| Problem                 | Fix                               |
| ----------------------- | --------------------------------- |
| ModuleNotFoundError     | `pip install -r requirements.txt` |
| MySQL Connection Failed | Start MySQL service               |
| API Limit Exceeded      | Wait for daily reset              |
| Port Already Used       | Change port number                |
| Tests Failing           | Remove invalid `.env` values      |

---

# 🔑 Free API Keys

## Groq API

[https://console.groq.com](https://console.groq.com)

## Gemini API

[https://aistudio.google.com](https://aistudio.google.com)

---

# 📈 Future Improvements

* ✅ JWT Authentication
* ✅ Multi-user Support
* ✅ Docker Deployment
* ✅ Kubernetes Scaling
* ✅ AI Stock Prediction
* ✅ News Sentiment Analysis
* ✅ Email Alerts
* ✅ Portfolio Recommendation Engine

---

# 👨‍💻 Author

## Pranav Kumar

* GitHub: [https://github.com/Pranavkas](https://github.com/Pranavkas)
* LinkedIn: [https://linkedin.com/in/pranav-kumar](https://www.linkedin.com/in/pranav-kashyap-709861229/)

---

# ⭐ Support

If you found this project useful:

🌟 Star the repository
🍴 Fork the project
🧠 Contribute improvements

---

# 📜 License

This project is licensed under the MIT License.

---

<p align="center">

### 🚀 Built with FastAPI + Streamlit + AI + Finance APIs

</p>
```
