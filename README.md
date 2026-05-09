# 📝 Complete README.md for StockMate AI (Copy Everything Below)

```markdown
# 🚀 StockMate AI

### AI-Powered Portfolio Assistant for Smart Investors

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35-red.svg)](https://streamlit.io)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📖 About The Project

**StockMate AI** is an intelligent portfolio assistant that helps investors track, analyze, and grow their investments. It combines real-time stock data with AI-powered chat to provide actionable insights.

### ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🤖 **AI Chat Assistant** | Ask questions about your portfolio (Groq + Gemini with auto-failover) |
| 📊 **Real-time Stock Prices** | Live data from Yahoo Finance |
| 💼 **Portfolio Tracking** | Track holdings, P&L, and returns |
| 📈 **Performance Charts** | Visualize profit/loss by stock |
| 🔍 **Stock Price Checker** | Search and add stocks instantly |
| 🔄 **Auto-failover** | Seamlessly switches between AI providers |

---

## 🛠️ Tech Stack

| Category | Technology | Purpose |
|----------|-----------|---------|
| **Backend** | FastAPI | REST API with streaming |
| **Frontend** | Streamlit | Interactive dashboard |
| **Database** | MySQL | Persistent storage |
| **AI Providers** | Groq (Primary) + Gemini (Backup) | Intelligent chat |
| **Stock Data** | Yahoo Finance | Real-time prices |
| **Testing** | Pytest + Mock | Unit tests without API keys |

---

## 📋 Prerequisites

Before you begin, ensure you have:

- ✅ **Python 3.11 or higher** ([Download](https://python.org))
- ✅ **MySQL Server** running locally ([Download](https://dev.mysql.com/downloads/mysql/))
- ✅ **Git** ([Download](https://git-scm.com))
- ✅ **API Keys** (free):
  - [Groq API Key](https://console.groq.com) - 14,400 requests/day free
  - [Gemini API Key](https://aistudio.google.com) - 1,500 requests/day free

---

## 🚀 Installation Guide

### Step 1: Clone the Repository

```bash
git clone https://github.com/Pranavkas/StockMate-AI.git
cd StockMate-AI
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables

```bash
# Copy the example file
cp .env.example .env

# Edit .env with your actual API keys
```

Your `.env` file should look like this:

```env
# Database
MYSQL_HOST=localhost
MYSQL_USER=root
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=stockmate_db

# AI Providers
GROQ_API_KEY=gsk_your_groq_key_here
GEMINI_API_KEY=AIzaSyD_your_gemini_key_here

# App Config
DEBUG=true
PORT=8000
```

### Step 5: Set Up MySQL Database

Open MySQL and run:

```sql
CREATE DATABASE stockmate_db;
USE stockmate_db;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE portfolios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) DEFAULT 'My Portfolio',
    FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE holdings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    portfolio_id INT NOT NULL,
    symbol VARCHAR(10) NOT NULL,
    shares DECIMAL(15,4) NOT NULL,
    buy_price DECIMAL(15,2) NOT NULL,
    buy_date DATE NOT NULL,
    FOREIGN KEY (portfolio_id) REFERENCES portfolios(id)
);

-- Insert sample data
INSERT INTO users (name, email) VALUES ('Demo User', 'demo@example.com');
INSERT INTO portfolios (user_id, name) VALUES (1, 'My Portfolio');
```

### Step 6: Run the Application

You need **two terminals**:

**Terminal 1 - Backend (FastAPI):**
```bash
uvicorn src.main:app --reload --port 8000
```

**Terminal 2 - Frontend (Streamlit):**
```bash
streamlit run app.py
```

### Step 7: Open Your Browser

- **Frontend UI:** http://localhost:8501
- **API Documentation:** http://localhost:8000/docs
- **AI Provider Status:** http://localhost:8000/ai/status

---

## 📡 API Endpoints

| Method | Endpoint | Description | Example |
|--------|----------|-------------|---------|
| GET | `/` | API information | `curl http://localhost:8000/` |
| GET | `/health` | Health check | `curl http://localhost:8000/health` |
| GET | `/portfolio/{user_id}` | Get portfolio | `curl http://localhost:8000/portfolio/1` |
| POST | `/portfolio/{user_id}/holdings` | Add holding | See below |
| POST | `/chat/stream` | AI chat (streaming) | See below |
| GET | `/price/{symbol}` | Stock price | `curl http://localhost:8000/price/RELIANCE` |
| GET | `/ai/status` | AI provider status | `curl http://localhost:8000/ai/status` |

### Example API Calls

**Add a holding:**
```bash
curl -X POST http://localhost:8000/portfolio/1/holdings \
  -H "Content-Type: application/json" \
  -d '{"symbol": "RELIANCE", "shares": 10, "buy_price": 2500}'
```

**Chat with AI:**
```bash
curl -X POST http://localhost:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"message": "How is my portfolio performing?", "user_id": 1}'
```

---

## 🧪 Running Tests

```bash
pytest tests/ -v
```

**Expected output:**
```
tests/test_agent.py::test_health_endpoint PASSED
tests/test_agent.py::test_agent_without_api_key PASSED
tests/test_agent.py::test_stock_service PASSED
tests/test_agent.py::test_chat_stream_mocked PASSED

====================== 4 passed in 0.5s ======================
```

> **Note:** Tests mock all external APIs and run without any API keys.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      User Browser                           │
│                  http://localhost:8501                      │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                   Streamlit Frontend                        │
│                   (app.py - Port 8501)                      │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    FastAPI Backend                          │
│                   (main.py - Port 8000)                     │
└─────────────┬──────────────────────────────┬────────────────┘
              │                              │
              ▼                              ▼
┌─────────────────────────┐    ┌─────────────────────────────┐
│      MySQL Database     │    │    Dual Provider AI Agent   │
│   (database.py)         │    │   (dual_provider_agent.py)  │
└─────────────────────────┘    └─────────────┬───────────────┘
                                              │
                    ┌─────────────────────────┼─────────────────────────┐
                    │                         │                         │
                    ▼                         ▼                         ▼
            ┌─────────────┐           ┌─────────────┐           ┌─────────────┐
            │    Groq     │           │   Gemini    │           │  Fallback   │
            │  (Primary)  │──────────▶│  (Backup)   │──────────▶│  Response   │
            │ Llama 3.3   │  (if fails)│ 2.0 Flash   │  (if fails)│  Message    │
            └─────────────┘           └─────────────┘           └─────────────┘
```

### AI Provider Failover Strategy

| Priority | Provider | Limit | Fallback Trigger |
|----------|----------|-------|------------------|
| 1st | **Groq** | 14,400 req/day | Rate limit, timeout, error |
| 2nd | **Gemini** | 1,500 req/day | Rate limit, timeout, error |
| 3rd | **Fallback** | Unlimited | Both providers fail |

---

## 📁 Project Structure

```
StockMate-AI/
│
├── src/                          # Backend source code
│   ├── __init__.py
│   ├── main.py                   # FastAPI endpoints
│   ├── database.py               # MySQL connection
│   ├── dual_provider_agent.py    # AI with failover
│   ├── stock_service.py          # Yahoo Finance API
│   └── gemini_agent.py           # Standalone Gemini
│
├── tests/                        # Unit tests
│   ├── __init__.py
│   └── test_agent.py             # Mocked LLM tests
│
├── web UI/
│   └── app.py                    # Streamlit frontend
│
├── requirements.txt              # Dependencies
├── .env.example                  # Environment template
├── .gitignore                    # Git ignore rules
└── README.md                     # This file
```

---

## ❓ Troubleshooting

### Common Issues & Solutions

| Problem | Solution |
|---------|----------|
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` |
| MySQL connection error | Start MySQL service: `net start MySQL` (Windows) or `sudo systemctl start mysql` (Linux) |
| API rate limit errors | Wait for quota reset (daily) or switch to fallback provider |
| Port 8000 already in use | Change port: `uvicorn src.main:app --reload --port 8001` |
| Tests fail | Ensure no `.env` file with API keys is interfering |

---

## 🔑 Getting Free API Keys

### Groq API Key (Primary - 14,400 req/day)
1. Go to https://console.groq.com
2. Sign up with Google or GitHub
3. Navigate to **API Keys** → **Create API Key**
4. Copy the key (starts with `gsk_`)

### Gemini API Key (Backup - 1,500 req/day)
1. Go to https://aistudio.google.com
2. Sign in with Google account
3. Click **Get API Key** → **Create API Key**
4. Copy the key (starts with `AIza`)

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- [Groq](https://groq.com) for free, fast LLM API
- [Google Gemini](https://deepmind.google/technologies/gemini/) for backup AI
- [Yahoo Finance](https://finance.yahoo.com) for stock market data
- [FastAPI](https://fastapi.tiangolo.com) for amazing web framework
- [Streamlit](https://streamlit.io) for easy UI development

---

## 📧 Contact

**Pranav Kumar**  
[GitHub](https://github.com/Pranavkas) | [LinkedIn]([https://linkedin.com/in/pranav-kumar](https://www.linkedin.com/in/pranav-kashyap-709861229/))

