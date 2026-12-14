# ✅ AskBuddy: Improved Version

This document explains how the first version of the Q&A chatbot was improved, step by step, and why each change was made.

---

## 🎯 Goals of the Improvement

| # | Problem in version 1 | Fix in version 2 |
|---|----------------------|------------------|
| 1 | AI reply was saved incorrectly (the question was stored instead) | Save `resp.content` |
| 2 | The bot forgot earlier messages | Send the full chat history to the model |
| 3 | Unused Gemini import and a misleading description | Removed the import and fixed the text |
| 4 | Typo in variable name (`qery`) and no input hint | Renamed to `query` and added a placeholder |

---

## 💻 Final Code

```python
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import streamlit as st

load_dotenv()
llm = ChatGroq(model="openai/gpt-oss-120b")

st.title("🤖 AskBuddy - Q&A Bot")
st.markdown("A Q&A chatbot built with LangChain and Groq")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    st.chat_message(message["role"]).markdown(message["content"])

query = st.chat_input("Ask me anything...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    st.chat_message("user").markdown(query)

    resp = llm.invoke(st.session_state.messages)

    st.chat_message("assistant").markdown(resp.content)
    st.session_state.messages.append({"role": "assistant", "content": resp.content})
```

---

## 🪜 The Improvement Process

### Step 1: Find the bugs by testing the app

The first step in improving any program is to run it and try to break it. Testing version 1 showed two problems:

1. After asking a question, the chat looked fine. After asking a **second** question, the first answer was replaced by a copy of the first **question**.
2. Asking "What is Python?" and then "Who created it?" gave a confused answer, because the model did not know what "it" meant.

### Step 2: Fix the saved reply (bug fix)

**Before:**

```python
st.session_state.messages.append({"role":"ai","content":qery})
```

**After:**

```python
st.session_state.messages.append({"role": "assistant", "content": resp.content})
```

**Why:** The history list is used to redraw the chat on every re-run. It must contain what the AI actually said (`resp.content`), not the user's question.

The role name was also changed from `"ai"` to `"assistant"`, which is the standard name used by most chat models and APIs.

### Step 3: Add conversation memory

**Before:**

```python
resp = llm.invoke(qery)
```

**After:**

```python
resp = llm.invoke(st.session_state.messages)
```

**Why:** `llm.invoke(qery)` sends only the latest question. A language model has no built-in memory, so it only knows what you send it each time. By sending the whole `messages` list, the model sees the entire conversation and can answer follow-up questions.

Because the user's message is added to the history **before** this call, the latest question is already included in the list.

### Step 4: Remove the unused import and fix the description

**Before:**

```python
from langchain_google_genai import ChatGoogleGenerativeAI
...
st.markdown("My qna chatbot with langchain and google_gemmnai")
```

**After:**

```python
st.markdown("A Q&A chatbot built with LangChain and Groq")
```

**Why:** The app uses Groq, not Gemini. An unused import adds confusion and forces users to install a package they don't need. The description should match what the code really does.

### Step 5: Clean up the code

| Change | Reason |
|--------|--------|
| `qery` renamed to `query` | Correct spelling makes code easier to read |
| `st.chat_input("Ask me anything...")` | Shows a hint inside the input box |
| `message["role"]` used directly | Removes two extra variables, so the loop is shorter |

---

## 🔄 How the App Works (Flow)

```
User types a question
        │
        ▼
Question is added to st.session_state.messages
        │
        ▼
Question is shown in a user chat bubble
        │
        ▼
Full history is sent to the model (llm.invoke)
        │
        ▼
Model returns an answer (resp.content)
        │
        ▼
Answer is shown in an assistant chat bubble
        │
        ▼
Answer is added to st.session_state.messages
```

On the next interaction, Streamlit re-runs the script, redraws all saved messages from `st.session_state`, and the cycle repeats.

---

## 🚀 How to Run

1. Install the requirements:

   ```bash
   pip install streamlit langchain-groq python-dotenv
   ```

2. Create a `.env` file:

   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

3. Start the app:

   ```bash
   streamlit run app.py
   ```

---

## 🧪 How to Test the Improvements

1. Ask: **"What is Python?"**
2. Then ask: **"Who created it?"**
   - ✅ The bot should answer about Python's creator, which shows memory works.
3. Ask a third question.
   - ✅ Earlier answers should stay on screen unchanged, which shows the bug fix works.

---

## 🔮 Next Improvements

- Add a **system prompt** to give the bot a personality or role
- **Stream** the answer word by word using `llm.stream(...)`
- Add a **"Clear chat"** button
- Add an option to switch between **Groq and Gemini** models
- Deploy the app on **Streamlit Community Cloud**
