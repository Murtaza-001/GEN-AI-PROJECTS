# 💬 Q&A Chatbot with Groq, LangChain & Streamlit

A conversational Q&A chatbot built with **Streamlit**, powered by an open-source LLM running on **Groq**. The agent can answer questions directly or use **Google Search (via Serper)** when it needs fresh information. Conversation context is remembered across turns using LangGraph's in-memory checkpointer.

---

## ✨ Features

- **Fast LLM inference** with Groq (`openai/gpt-oss-120b`)
- **Live web search** through the Google Serper API
- **Streaming responses**: tokens appear in the UI as they are generated
- **Conversation memory** using LangGraph `MemorySaver`
- **Chat history display** that persists across Streamlit reruns via `st.session_state`
- **Agent-based design** using LangChain's `create_agent`

---

## 🧱 Tech Stack

| Component | Purpose |
|-----------|---------|
| [Streamlit](https://streamlit.io/) | Web UI and chat interface |
| [LangChain](https://python.langchain.com/) | Agent creation and tool integration |
| [LangGraph](https://langchain-ai.github.io/langgraph/) | Checkpointing / memory (`MemorySaver`) |
| [Groq](https://groq.com/) (`langchain-groq`) | LLM provider |
| [Serper](https://serper.dev/) | Google Search API |
| python-dotenv | Loads API keys from a `.env` file |

---

## 📋 Prerequisites

- Python 3.10+
- A **Groq API key**: https://console.groq.com/
- A **Serper API key**: https://serper.dev/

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

Or put them in a `requirements.txt`:

```text
streamlit
langchain
langchain-groq
langchain-community
langgraph
python-dotenv
```

and run:

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
SERPER_API_KEY=your_serper_api_key_here
```

> ⚠️ Never commit your `.env` file. Add it to `.gitignore`.

### 5. Run the app

```bash
streamlit run app.py
```

Replace `app.py` with whatever your file is named. The app opens at `http://localhost:8501`.

---

## 🧠 How It Works

1. **Environment loading**: `load_dotenv()` reads the API keys from `.env`.
2. **LLM setup**: `ChatGroq` connects to Groq's `openai/gpt-oss-120b` model with streaming enabled.
3. **Search tool**: `GoogleSerperAPIWrapper().run` is passed to the agent as a tool for Google searches.
4. **Memory**: A `MemorySaver` checkpointer is stored in `st.session_state`, so it survives Streamlit's script reruns. A `history` list is stored alongside it to re-render past messages.
5. **Agent**: `create_agent` wires together the model, the search tool, the checkpointer and a system prompt.
6. **Chat loop**:
   - Past messages are redrawn from `st.session_state.history`.
   - New input from `st.chat_input` is shown and saved to history.
   - `agent.stream(..., stream_mode="messages")` streams the response chunk by chunk.
   - Chunks are accumulated and written live into an `st.empty()` placeholder.
   - The final answer is appended to history.

### Flow Diagram

```text
User input ──► Streamlit chat_input
                    │
                    ▼
            LangChain Agent ◄──── MemorySaver (thread_id = "1")
              │         │
              ▼         ▼
        Groq LLM    Serper Search Tool
              │
              ▼
     Streamed tokens ──► Streamlit UI
```

---

## 🗂️ Project Structure

```text
.
├── app.py          # Main Streamlit application
├── .env            # API keys (not committed)
├── requirements.txt
└── README.md
```

---

## ⚙️ Configuration

| Setting | Location | Description |
|---------|----------|-------------|
| `model` | `ChatGroq(model=...)` | Change to any Groq-supported model |
| `system_prompt` | `create_agent(...)` | Controls the assistant's behavior |
| `thread_id` | `agent.stream(..., config)` | Identifies the conversation thread for memory |
| `tools` | `create_agent(tools=[...])` | Add or remove tools the agent can use |

---

## 💡 Usage Example

> **You:** Who won the most recent FIFA World Cup?
> **AI:** *(searches Google if needed, then streams the answer)*

> **You:** And who scored the most goals?
> **AI:** *(uses the earlier context to answer the follow-up)*

---

## ⚠️ Known Limitations & Improvement Ideas

- **Single shared thread**: `thread_id` is hardcoded to `"1"`, so all browser sessions of the running app share the same memory on the agent side. Generate a unique ID per session, for example:
  ```python
  import uuid
  if "thread_id" not in st.session_state:
      st.session_state.thread_id = str(uuid.uuid4())
  ```
- **In-memory only**: `MemorySaver` is lost when the server restarts. Use a persistent checkpointer (SQLite or Postgres) for production.
- **Tool output in the stream**: with `stream_mode="messages"`, chunks can include tool messages as well as AI tokens. You may want to filter for AI message chunks only so raw search results don't appear in the reply.
- **Debug print**: `print(st.session_state.memory)` is only useful for debugging and can be removed.
- **Agent re-created on every rerun**: Streamlit reruns the script on each interaction, so the agent is rebuilt each time. Consider caching it with `@st.cache_resource` or storing it in `st.session_state`.
- **UI typo**: the header text reads "qroke and stramlit". It should be "Groq and Streamlit".

---

## 🛠️ Troubleshooting

| Problem | Fix |
|---------|-----|
| `GROQ_API_KEY` not found | Check that `.env` exists in the same directory you run the app from |
| Search not working | Verify `SERPER_API_KEY` is set and has remaining credits |
| `ImportError` for `create_agent` | Update LangChain: `pip install -U langchain langgraph` |
| Model not found | Confirm the model name is currently available in your Groq console |

---

## 📄 License

This project is open source. Add your preferred license here (e.g. MIT).

---

## 🙌 Acknowledgements

- [Groq](https://groq.com/) for fast inference
- [LangChain](https://www.langchain.com/) and [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Serper](https://serper.dev/) for the Google Search API
- [Streamlit](https://streamlit.io/) for the UI framework
