# 💬 Q&A Chatbot with Groq, LangChain & Streamlit

A conversational Q&A chatbot built with **Streamlit**, powered by an open-source LLM running on **Groq**. The agent can answer questions directly or use **Google Search (via Serper)** when it needs fresh information. Conversation context is remembered across turns using LangGraph's in-memory checkpointer.

<img width="1920" height="973" alt="Screenshot (40)" src="https://github.com/user-attachments/assets/20690e70-6311-491a-a0bb-79b53b8121a8" />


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

## 🏗️ Architecture

<img width="1250" height="713" alt="Q A Chatbot Architecture" src="https://github.com/user-attachments/assets/37a53805-566d-4711-ad94-860a5bde83ff" />


The diagram is split into three layers, from left to right:

### 1. User experience
- **User**: asks questions in natural language.
- **Streamlit chat interface**: renders the conversation and passes each message to the agent. Replies are streamed back and displayed here.

### 2. Conversation & orchestration
- **Conversational agent (LangChain + LangGraph)**: the core of the app. For every message it decides whether to answer directly or to call the web search tool first.
- **In-memory checkpointer (`MemorySaver`)**: the agent reads from and writes to it on every turn, so follow-up questions such as *"And who scored the most goals?"* keep their context.

### 3. Model & search services
- **Groq**: runs the open-source LLM (`openai/gpt-oss-120b`). The agent sends the conversation to Groq for **inference** and receives the generated tokens.
- **Serper (Google Search tool)**: called only **when needed**, for example when the question requires fresh information.
- **Google Search**: Serper queries Google and returns the search results to the agent, which uses them to build the final answer.

### Request flow in short
1. The user types a message in the Streamlit chat box.
2. The agent loads previous context from the checkpointer.
3. The agent sends the conversation to Groq and either gets an answer directly or decides to call Serper.
4. If Serper is called, the search results go back to the agent and then to Groq to write the final answer.
5. The answer is streamed to the Streamlit UI and the checkpointer is updated.

---

## 🖼️ Demo Screenshot

<img width="1920" height="973" alt="Screenshot (40)" src="https://github.com/user-attachments/assets/82ba73bd-f03d-4e05-b219-4b5fa9632a31" />


The screenshot shows the app running locally at `http://localhost:8501` with a two-turn conversation:

1. **First question:** *"Who won the most recent FIFA World Cup"*. The agent replies that the latest completed men's tournament is Qatar 2022, won by Argentina on penalties against France, and also mentions the 2023 Women's World Cup (won by Spain).
2. **Follow-up question:** *"And who scored the most goals"*. The question never mentions the World Cup, but the agent still understands it, because the conversation context is kept in the `MemorySaver` checkpointer. It answers that Kylian Mbappé was the top scorer at Qatar 2022 with 8 goals.
3. **Chat input:** the box at the bottom is ready for the next message while the previous replies stay on screen, thanks to `st.session_state.history`.

> **Note:** the second answer in the screenshot contains raw search snippets mixed into the text. This is the "tool output in the stream" limitation described in [Known Limitations](#️-known-limitations--improvement-ideas). The page title also shows the typo "qroke and stramlit" mentioned there.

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

### Flow Diagram (text version)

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
├── assets/
│   ├── architecture.png   # Architecture diagram
│   └── demo.png           # App screenshot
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

## 🙌 Acknowledgements

- [Groq](https://groq.com/) for fast inference
- [LangChain](https://www.langchain.com/) and [LangGraph](https://langchain-ai.github.io/langgraph/)
- [Serper](https://serper.dev/) for the Google Search API
- [Streamlit](https://streamlit.io/) for the UI framework
