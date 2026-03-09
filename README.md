# 💬 Quotes Recommendation Chatbot

An AI-powered chatbot that recommends quotes based on your mood – built with **Rasa NLU**, **Flask**, and a premium **glassmorphism** web interface.

![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Rasa](https://img.shields.io/badge/Rasa-3.x-blueviolet) ![Flask](https://img.shields.io/badge/Flask-3.x-green)

---

## ✨ Features

- **Intent Recognition** – Understands motivation, inspiration, love, funny, success, greetings, and more
- **60+ Curated Quotes** – Multiple quotes per category to avoid repetition
- **Custom Action Server** – `action_recommend_quote` selects random quotes and remembers context
- **Follow-up Support** – Say "yes" to get another quote from the same category
- **Premium UI** – Dark glassmorphism theme with smooth animations and typing indicators
- **Mobile Responsive** – Works beautifully on all screen sizes

---

## 📁 Project Structure

```
Quotes-recomendation-bot-using-RASA-NLU/
├── config.yml                 # Rasa NLU pipeline & policies
├── domain.yml                 # Intents, responses, slots, actions
├── credentials.yml            # REST channel config
├── endpoints.yml              # Action server endpoint
├── requirements.txt           # Python dependencies
├── app.py                     # Flask backend server
│
├── data/
│   ├── nlu.yml                # Training examples (150+)
│   ├── stories.yml            # Conversation flows
│   └── rules.yml              # Deterministic rules
│
├── actions/
│   ├── __init__.py
│   └── actions.py             # Custom action: action_recommend_quote
│
├── templates/
│   └── index.html             # Chat interface HTML
│
├── static/
│   ├── css/
│   │   └── style.css          # Glassmorphism dark theme
│   └── js/
│       └── script.js          # Chat UI logic
│
└── models/                    # Trained models (generated)
```

---

## 🚀 Setup & Run

### Prerequisites
- Python 3.9 or 3.10 (Rasa may not support 3.12+)
- pip

### Step 1 – Create Virtual Environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### Step 2 – Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3 – Train the Rasa Model

```bash
rasa train
```

This will generate a trained model in the `models/` directory.

### Step 4 – Start the Action Server (Terminal 1)

```bash
rasa run actions
```

### Step 5 – Start the Rasa Server (Terminal 2)

```bash
rasa run --enable-api --cors "*"
```

### Step 6 – Start the Flask Backend (Terminal 3)

```bash
python app.py
```

### Step 7 – Open the Chatbot

Navigate to **http://127.0.0.1:5000** in your browser.

---

## 💬 Example Conversation

```
User:  hi
Bot:   Hello! 👋 I'm your Quotes Bot...

User:  I need motivation
Bot:   Here's a motivation quote for you 💪:
       "Push yourself, because no one else is going to do it for you."
Bot:   Would you like another quote?

User:  yes
Bot:   Here's a motivation quote for you 💪:
       "The only way to do great work is to love what you do." — Steve Jobs

User:  thanks bye
Bot:   Goodbye! Stay inspired and keep going! 🚀
```

---

## 🧠 Supported Intents

| Intent | Example Phrases |
|---|---|
| `greet` | hi, hello, hey, good morning |
| `motivation` | motivate me, I need motivation |
| `inspiration` | inspire me, give me an inspirational quote |
| `love` | love quote, something romantic |
| `funny` | make me laugh, funny quote |
| `success` | success quote, how to be successful |
| `ask_help` | help, what can you do |
| `affirm` | yes, sure, absolutely |
| `deny` | no, I'm good, that's enough |
| `goodbye` | bye, see you later, take care |

---

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| NLU & Dialogue | Rasa Open Source 3.x |
| Backend | Flask 3.x |
| Frontend | HTML5, CSS3, JavaScript (Vanilla) |
| API | REST (Flask ↔ Rasa webhook) |

---

## 📄 License

This project is for academic purposes.
