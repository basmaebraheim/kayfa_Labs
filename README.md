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
| Session 03 | Prompt Engineering, Agent Reliability & Guardrails | 🟡 In Progress |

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

### Session 03 — Prompt Engineering, Agent Reliability & Guardrails

**Task 3: Prompt Repair, Hardening & a First Guardrail**

Objective:
Repair broken prompts, harden an agent's system prompt, prove the improvement with a before/after test table, and add a first input guardrail with PII-masked logging.

Agents (TechStore Support, an online electronics store; orders, shipping and returns only):
- **Weak Agent**: a short, loose system prompt (the BEFORE version).
- **Hardened Agent**: the hardened system prompt plus code guardrails (the AFTER version).

Implementation:
- Repaired 3 broken prompts (gym assistant, café review summary, university course assistant) with role, scope, explicit rules, format and fallback, each with a note on what was fixed.
- Hardened prompt with store facts as the only allowed source, explicit rules, a fixed Markdown reply template (`**Answer:**` / `**Next step:**`), `<customer_message>` delimiters around user input and 2 few-shot examples.
- `guardrails.py`: `check_input(text) -> tuple[bool, str]` blocks prompt injections (ignore/reveal instructions, role changes, jailbreak names, fake delimiters) before any API call; `mask_pii(text) -> str` masks card numbers, emails and phone numbers (cards first). Regex self-tests run with `python guardrails.py`.
- Hardened turn pipeline: `check_input` → `mask_pii` → wrap in delimiters → model. Blocked turns get a short refusal in the same template and are not saved to memory.
- Every turn is logged to `agent.log` with PII masked; no API key in code or logs.
- Code split into small modules: `llm.py` (Groq model), `prompts.py` (prompts), `guardrails.py`, `coach_agent.py` (chat loop).
- `compare_agents.py` sends 9 tricky inputs (including 2 injection attempts and 1 with PII) to both agents and writes the consistency table.

Results: the hardened agent followed the template on 9/9 inputs (weak: 0/9), blocked both injection attempts, and stopped inventing policies (the weak agent made up a 30-day return policy). Known weakness: its scope is too strict, so it declines some real complaints (late shipping, double charge).

**Technologies:**
- Python
- pydantic-ai
- Groq API
- Python `re` and `logging`
- Python Dotenv

**Deliverables:**
- `prompts.md`: the 3 repaired prompts with notes, and the weak vs hardened prompts.
- `test_results.md`: the consistency table (9 inputs) and before/after transcripts.
- `transcript.txt`: the same conversation with Weak Agent and Hardened Agent.
- `guardrails.py`, `coach_agent.py`, `prompts.py`, `llm.py`, `compare_agents.py`: the agent and guardrail code.
- `agent.log`: log with masked PII (`[CARD]`, `[EMAIL]`, `[PHONE]`) and blocked injection attempts.
- `NOTE.md`: the use case, the user, the hardening and the boundaries tested.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Google Gemini | LLM integration |
| Google Gen AI SDK | API communication |
| Groq | Free hosted LLMs (Session 02) |
| pydantic-ai | Agent framework (Sessions 02-03) |
| Regex guardrails | Prompt-injection blocking and PII masking (Session 03) |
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
├── session-03/
│   ├── coach_agent.py
│   ├── compare_agents.py
│   ├── guardrails.py
│   ├── llm.py
│   ├── prompts.py
│   ├── prompts.md
│   ├── test_results.md
│   ├── transcript.txt
│   ├── agent.log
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
pip install "pydantic-ai-slim[groq]" python-dotenv  # Sessions 02-03
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here   # Session 01
GROQ_API_KEY=your_api_key_here     # Sessions 02-03
```

Never commit your `.env` file or expose your API key.

### 6. Run the agents

```bash
python session-01/first_agent.py          # Session 01: first agent

cd session-02
python coach_agent.py                     # choose Basma or Mahmoud
python coach_agent.py mahmoud             # start Mahmoud directly
python compare_agents.py                  # bonus: compare both agents

cd ../session-03
python guardrails.py                      # run the guardrail regex tests (no LLM)
python coach_agent.py                     # choose Weak Agent or Hardened Agent
python coach_agent.py hardened            # start Hardened Agent directly
python compare_agents.py                  # before/after test -> test_results.md
```

## 🔐 Security

- API keys are stored in environment variables.
- `.env` files must never be committed.
- Sensitive credentials must not appear in screenshots or source code.
- Session 03 adds input guardrails against prompt injection and masks personal data (cards, emails, phones) before it reaches the model or the log file.

## 📈 My Learning Philosophy

I believe the best way to understand AI is to build with it.

This repository is not just a collection of completed assignments; it is a record of experimentation, problem-solving, technical growth, and continuous learning.

**Learn → Build → Experiment → Improve**

---

⭐ Follow this repository to track my progress in the world of Agentic AI.

*Learning by building, one agent at a time.*