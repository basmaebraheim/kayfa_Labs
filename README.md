# 🚀 Kayfa Labs — Agentic AI Diploma

A hands-on learning repository documenting my journey through the **Kayfa Academy – Agentic AI Diploma**.

This repository contains practical labs, weekly assignments, experiments, and mini-projects focused on understanding and building intelligent AI agents.

## 🎯 Learning Goals

- Understand Large Language Models (LLMs) and how they work.
- Learn the fundamentals of Agentic AI.
- Build AI agents using Python.
- Explore prompting techniques and system instructions.
- Understand reasoning, planning, memory, and decision-making.
- Learn how agents interact with external tools and APIs.
- Design and build practical AI-powered applications.

## 📚 Course Content & Progress

| Session | Topic | Status |
|---|---|---|
| Session 01 | Welcome to Agentic AI: Concepts, Use Cases & Your First Agent | 🟡 In Progress |
| Session 02 | Building Your First Real Agent: Memory, Error Handling & Personalities | 🟡 In Progress |
| Session 03 | Coming Soon | ⏳ Upcoming |

## 🧪 Practical Labs

### Session 01 — Your First AI Agent

**Task 1: Run & Personalize Your First Agent**

Objective:
Build and customize a conversational AI agent with a specific personality and purpose using a system prompt.

Implementation:
- Created a Python virtual environment.
- Integrated Google Gemini API.
- Configured environment variables using `.env`.
- Designed a custom system prompt for an Agentic AI Learning Coach.
- Added a welcome message.
- Implemented a message counter.
- Added clean conversation exit handling.
- Maintained conversation context between messages.

**Technologies:**
- Python
- Google Gemini API
- Google Gen AI SDK
- Python Dotenv

**Deliverables:**
- Modified Python agent implementation.
- Screenshot demonstrating the agent conversation.

### Session 02 — Building Your First Real Agent

**Task 2: Build Your Own Conversational Agent**

Objective:
Build an agent for a real use case with a purposeful system prompt, memory across turns, graceful exit and API error handling, plus a second agent with a clearly different personality.

Agents:
- **Basma**: a friendly Agentic AI learning coach for software engineers who are new to AI agents.
- **Mahmoud**: a high-energy personal trainer for sports exercises (تمارين رياضية) for busy adults and desk workers. Replies in Arabic or English.

Implementation:
- Built the agents with **pydantic-ai** on a free **Groq** model (`openai/gpt-oss-120b`).
- System prompts with role, audience and tone, scope, boundaries and a fallback for each agent.
- Boundaries: off-topic questions are declined; Basma never invents APIs or writes graded work; Mahmoud never diagnoses injuries or gives medical advice and sends health questions to a doctor.
- Memory across turns using `message_history` and `result.all_messages()`, with a `/history` command to inspect it.
- Graceful `exit` / `quit` with a goodbye, and no API call on empty input.
- `try/except` with friendly messages for a rejected key (401), rate limits (429), other service errors and network failures.
- API key loaded from `.env` with `load_dotenv()`; `.env` is git-ignored and `.env.example` is provided.
- Bonus: `compare_agents.py` asks both agents the same 3 questions and saves the answers to `comparison.md`.

**Technologies:**
- Python
- pydantic-ai
- Groq API
- Python Dotenv

**Deliverables:**
- `coach_agent.py`: both agents (choose Basma or Mahmoud at startup).
- `compare_agents.py` and `comparison.md`: the bonus comparison.
- `transcript.txt`: a 6-turn conversation that proves memory.
- `NOTE.md`: the use case, the user, and the boundaries tested.
- `.env.example`

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Google Gemini | LLM integration |
| Google Gen AI SDK | API communication |
| Groq | Free hosted LLMs (Session 02) |
| pydantic-ai | Agent framework (Session 02) |
| python-dotenv | Environment variable management |
| Git & GitHub | Version control and documentation |

## 📁 Repository Structure

```text
kayfa_Labs/
│
├── session-01/
│   ├── first_agent.py
│   ├── first_agent_groq.py
│   └── screenshots/
│
├── session-02/
│   ├── coach_agent.py
│   ├── compare_agents.py
│   ├── support_agent.py
│   ├── comparison.md
│   ├── transcript.txt
│   ├── NOTE.md
│   └── .env.example
│
├── .gitignore
└── README.md
```

## ⚙️ Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/basmaebraheim/kayfa_Labs.git
cd kayfa_Labs
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows:**

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install google-genai python-dotenv          # Session 01
pip install "pydantic-ai-slim[groq]" python-dotenv  # Session 02
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here   # Session 01
GROQ_API_KEY=your_api_key_here     # Session 02
```

Never commit your `.env` file or expose your API key.

### 6. Run the agents

```bash
python session-01/first_agent.py          # Session 01: first agent

cd session-02
python coach_agent.py                     # choose Basma or Mahmoud
python coach_agent.py mahmoud             # start Mahmoud directly
python compare_agents.py                  # bonus: compare both agents
```

## 🔐 Security

- API keys are stored in environment variables.
- `.env` files must never be committed.
- Sensitive credentials must not appear in screenshots or source code.

## 📈 My Learning Philosophy

I believe the best way to understand AI is to build with it.

This repository is not just a collection of completed assignments; it is a record of experimentation, problem-solving, technical growth, and continuous learning.

**Learn → Build → Experiment → Improve**

---

⭐ Follow this repository to track my progress in the world of Agentic AI.

*Learning by building, one agent at a time.*