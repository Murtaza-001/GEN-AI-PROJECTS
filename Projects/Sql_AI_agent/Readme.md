# 📃 Task Bot: Manage Your Tasks with Groq, LangChain & Streamlit

A chat-based task manager built with **Streamlit**, powered by an open-source LLM running on **Groq**. Describe what you want in plain English and the agent writes the SQL, runs it on a **SQLite** database and shows the result. Conversation context is kept using LangGraph's in-memory checkpointer.

<!-- Add a screenshot at assets/demo.png -->
![Task Bot screenshot](assets/demo.png)

---

## ✨ Features

- **Natural language CRUD**: create, read, update and delete tasks by chatting
- **Fast LLM inference** with Groq (`openai/gpt-oss-120b`)
- **SQL tools** from LangChain's `SQLDatabaseToolkit`
- **Persistent tasks** stored in SQLite (`my_task.db`)
- **Conversation memory** using LangGraph `InMemorySaver`
- **Chat history display** across Streamlit reruns via `st.session_state`
- **Cached agent** with `@st.cache_resource`

---

## 🧱 Tech Stack

| Component | Purpose |
|-----------|---------|
| [Streamlit](https://streamlit.io/) | Web UI and chat interface |
| [LangChain](https://python.langchain.com/) | Agent creation and SQL toolkit |
| [LangGraph](https://langchain-ai.github.io/langgraph/) | Checkpointing / memory (`InMemorySaver`) |
| [Groq](https://groq.com/) (`langchain-groq`) | LLM provider |
| [SQLite](https://sqlite.org/) | Task storage |
| python-dotenv | Loads API keys from a `.env` file |

---

## 🏗️ Architecture

```mermaid
flowchart LR
    U([User]) <--> S[Streamlit chat UI]
    S <--> A[LangChain agent]
    A <--> M[(InMemorySaver)]
    A <--> G[Groq LLM]
    A <--> T[SQL toolkit]
    T <--> D[(SQLite: my_task.db)]
```

### 1. User experience
- **User**: types requests in natural language.
- **Streamlit chat interface**: shows the conversation and passes each message to the agent.

### 2. Conversation & orchestration
- **Agent**: decides which SQL tool to use, reads the result and writes the reply.
- **Checkpointer**: keeps context, so a follow-up like *"Mark that one as completed"* can work.

### 3. Model & data
- **Groq**: runs the LLM that plans the steps and writes the SQL.
- **SQL toolkit**: lists tables, reads the schema, checks queries and runs them.
- **SQLite**: stores the `tasks` table.

### Request flow in short
1. The user types a message.
2. The agent loads earlier context from the checkpointer.
3. The LLM chooses a SQL tool and writes a query.
4. The query runs on SQLite and the result goes back to the LLM.
5. The final answer is shown in the chat and the checkpointer is updated.

---

## 🗃️ Database Schema

| Column | Type | Notes |
|--------|------|-------|
| `id` | INTEGER | Primary key, auto-increment |
| `title` | TEXT | Required |
| `description` | TEXT | Optional |
| `status` | TEXT | `pending` (default), `in_progress`, `completed` |
| `created_at` | TIMESTAMP | Defaults to the current time (UTC) |

---

## 📋 Prerequisites

- Python 3.10+
- A **Groq API key**: https://console.groq.com/

---

## 🚀 Setup

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd <your-repo-folder>
```

### 2. Create and activate a virtual environment (recommended)

```bash
python -m venv venv

# Linux / macOS
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install streamlit langchain langchain-groq langchain-community langgraph python-dotenv
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

> ⚠️ Never commit your `.env` file. Add it to `.gitignore`.

### 5. Run the app

```bash
streamlit run app.py
```

Replace `app.py` with your file name. The app opens at `http://localhost:8501` by default.

---

## 🧠 How It Works

1. **Environment loading**: `load_dotenv()` reads the API key from `.env`.
2. **Database**: `SQLDatabase` opens `my_task.db` and the `tasks` table is created if missing.
3. **LLM setup**: `ChatGroq` connects to the model on Groq.
4. **Tools**: `SQLDatabaseToolkit` provides the SQL tools.
5. **Agent**: `create_agent` combines the model, tools, checkpointer and system prompt.
6. **Chat loop**: past messages are redrawn, new input goes to `agent.invoke`, and the last message is displayed.

### Flow Diagram (text version)

```text
User input ──► Streamlit chat_input
                    │
                    ▼
            LangChain Agent ◄──── InMemorySaver (thread_id = "1")
              │         │
              ▼         ▼
        Groq LLM    SQL Toolkit ──► SQLite (my_task.db)
              │
              ▼
        Final answer ──► Streamlit UI
```

---

## 🗂️ Project Structure

```text
.
├── app.py          # Main Streamlit application
├── assets/
│   └── demo.png    # App screenshot
├── my_task.db      # Created on first run
├── .env            # API key (not committed)
└── README.md
```

---

## ⚙️ Configuration

| Setting | Location | Description |
|---------|----------|-------------|
| `model` | `ChatGroq(model=...)` | Change to another Groq model that supports tool calling |
| `system_promt` | `create_agent(...)` | Controls the assistant's behaviour |
| `thread_id` | `agent.invoke(..., config)` | Identifies the conversation for memory |
| Database URI | `SQLDatabase.from_uri(...)` | Where tasks are stored |

---

## 💡 Usage Examples

> **You:** Add a task to study Linux permissions
> **AI:** *(inserts the task and confirms it)*

> **You:** Mark it as in progress
> **AI:** *(updates the status using the earlier context)*

> **You:** Show all my tasks
> **AI:** *(lists up to 10 tasks, newest first, in a table)*

---

## ⚠️ Known Limitations & Improvement Ideas

- **New database on first run**: the table is created after `SQLDatabase` reads the table list, so restart the app once, or call `SQLDatabase.from_uri(...)` again after creating the table.
- **Single shared thread**: all users share `thread_id = "1"`. Generate one per session with `uuid`.
- **In-memory only**: chat memory is lost on restart. Tasks remain in SQLite.
- **Unrestricted SQL**: the agent can delete data or drop tables. Add guardrails before sharing the app.
- **Unused variable**: `memory = InMemorySaver()` can be removed.
- **Typos**: the header reads "Manage yout Tasks"; `promt` should be `prompt`.
- **Dependency**: `langchain-community` is being discontinued, so plan to migrate.

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---------|-----|
| `GROQ_API_KEY` not found | Check that `.env` is in the folder you run the app from |
| Agent cannot find the `tasks` table | Restart the app |
| `ImportError` for `create_agent` | Run `pip install -U langchain langgraph` |
| Model not found | Check the model name in your Groq console |

---

## 🙌 Acknowledgements

- [Groq](https://groq.com/) for fast inference
- [LangChain](https://www.langchain.com/) and [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Streamlit](https://streamlit.io/) for the UI framework
