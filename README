# 🧠 NuroSync

### AI-Powered Personalized Career Mentor (Discord Bot)

NuroSync is an **intelligent conversational system** designed to provide **personalized career guidance and learning support** using Large Language Models (LLMs).

Unlike traditional chatbots, NuroSync analyzes the user's **profile, goals, and conversation history** to generate **context-aware mentoring and development recommendations**.

The system runs as a **Discord bot**, allowing users to interact naturally within a familiar collaborative environment.

---

# 🚀 Motivation

Learning platforms and career tools are often **generic and static**.

NuroSync explores a different approach:

> Build an AI mentor that **adapts to each individual user**.

By combining **profile analysis, conversational memory, and LLM reasoning**, NuroSync creates a **dynamic and personalized learning assistant**.

---

# ✨ Key Features

## 📄 Profile Analysis

Users upload their CV or profile.

```
/upload
```

The system extracts:

* skills
* expertise domains
* experience level
* potential career paths

Users can view their parsed profile with:

```
/myprofile
```

---

## 💬 Contextual AI Chat

```
/chat
```

NuroSync supports **multi-turn contextual conversations** using a lightweight **Retrieval-Augmented Generation (RAG)** approach.

The system:

1. Stores conversation history
2. Retrieves relevant context
3. Injects it into the LLM prompt
4. Generates personalized responses

---

## 🎭 Interactive Career Scenarios

Users can practice real-world situations:

```
/start_scenario
```

Examples include:

* job interviews
* networking conversations
* negotiation situations
* career decision challenges

Responses are evaluated using:

```
/answer
```

The AI provides feedback and improvement suggestions.

---

## 📈 Personalized Development Plans

Users can generate a structured roadmap:

```
/generate_plan
```

The system produces a **3-month learning plan**, including:

* skills to develop
* suggested resources
* recommended projects
* milestones

Progress can be tracked via:

```
/myprogress
```

---

# 🧩 Architecture

The project follows a **modular architecture separating interface, business logic, and AI services**.

```
nurosync/

├── bot.py                  # Discord bot entry point
│
├── config/
│   └── config.py           # Environment configuration
│
├── cogs/                   # Discord command modules
│   ├── chat_cog.py
│   ├── profile_cog.py
│   ├── scenario_cog.py
│   └── development_cog.py
│
├── services/               # Business logic
│   ├── conversation_service.py
│   ├── profile_analyzer.py
│   └── scenario_engine.py
│
├── llm/                    # LLM interaction layer
│   └── gemini_client.py
│
├── database/
│   ├── database.py
│   └── models.py
│
├── data/
│   └── nurosync.db
│
└── requirements.txt
```

This structure allows the system to remain **scalable, modular, and easy to extend**.

---

# 🛠 Tech Stack

| Component     | Technology          |
| ------------- | ------------------- |
| Language      | Python              |
| Bot Framework | discord.py          |
| LLM API       | Google Gemini       |
| Database      | SQLite + SQLAlchemy |
| Configuration | python-dotenv       |

---

# ⚙️ Installation

Clone the repository:

```
git clone https://github.com/yourusername/nurosync.git
cd nurosync
```

Create a virtual environment:

```
python -m venv .venv
```

Activate it:

Linux / Mac:

```
source .venv/bin/activate
```

Windows:

```
.venv\Scripts\activate
```

Install dependencies:

```
pip install -r requirements.txt
```

Create the environment file:

```
cp .env.example .env
```

Then fill in your API keys.

---

# ▶️ Running the Bot

Start the bot:

```
python bot.py
```

Once running, the bot will connect to Discord and respond to slash commands.

---

# 🔬 Future Improvements

Planned extensions include:

* Long-term memory via vector databases
* Improved CV parsing using embeddings
* Skill graph construction
* User analytics dashboard
* Reinforcement learning from feedback

---

# 🤝 Contributing

Contributions are welcome.

1. Fork the repository
2. Create a feature branch
3. Submit a pull request

---

# 📜 License

MIT License

---

# 👤 Author

NuroSync Project

AI-powered personalized mentoring and learning systems.

⭐ If you find this project interesting, consider starring the repository.
