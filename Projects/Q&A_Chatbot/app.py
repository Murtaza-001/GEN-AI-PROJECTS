# ---------- Imports ----------
from langchain_groq import ChatGroq                                    # Groq's LLM wrapper for LangChain (fast inference)
from langchain_community.utilities import GoogleSerperAPIWrapper       # Tool to run Google searches via the Serper API
from langgraph.checkpoint.memory import MemorySaver                    # Stores conversation state in RAM so the agent remembers earlier messages
from langchain.agents import create_agent                              # Helper that builds an agent (LLM + tools + memory)
import streamlit as st                                                 # Web UI framework for the chatbot interface
from dotenv import load_dotenv                                         # Loads API keys from a .env file

# Load environment variables (GROQ_API_KEY, SERPER_API_KEY) from the .env file
load_dotenv()

# ---------- Model and Tool Setup ----------
# Create the LLM using Groq; streaming=True lets tokens arrive one by one
llm = ChatGroq(model='openai/gpt-oss-120b', streaming=True)

# Google search tool; reads SERPER_API_KEY from the environment
search = GoogleSerperAPIWrapper()

# ---------- Session State (persists across Streamlit reruns) ----------
# Streamlit reruns the whole script on every interaction, so anything that
# must survive (memory, chat history) is stored in st.session_state.
if 'memory' not in st.session_state:
    st.session_state.memory = MemorySaver()   # Agent's conversation memory (checkpointer)
    st.session_state.history = []             # List of messages used to redraw the chat on screen

# ---------- Agent Creation ----------
agent = create_agent(
    model=llm,                                    # The brain: Groq LLM
    tools=[search.run],                           # Tool the agent can call when it needs web info
    checkpointer=st.session_state.memory,         # Saves/restores conversation state per thread_id
    system_prompt="you are a helpful assistant for QNA can also use google"  # Sets the agent's behavior
)

# Debug: prints the memory object in the terminal
print(st.session_state.memory)

# ---------- UI: Title ----------
st.header("💬 Qna chatbot with qroke and stramlit")

# ---------- UI: Redraw Previous Messages ----------
# Since the script reruns each time, we re-display the whole saved history
for message in st.session_state.history:
    role = message['role']                         # "user" or "ai"
    content = message['content']                   # The message text
    st.chat_message(role).markdown(content)        # Show it in a chat bubble

# ---------- UI: User Input ----------
# Chat input box at the bottom of the page; returns None until the user submits
qery = st.chat_input("Enter your chat")

# ---------- Handle a New Message ----------
if qery:
    # Show the user's message immediately
    st.chat_message('user').markdown(qery)
    # Save it to history so it's redrawn on the next rerun
    st.session_state.history.append({"role": "user", "content": qery})

    # Send the query to the agent and get a streaming response
    resp = agent.stream(
        {"messages": [{"role": "user", "content": qery}]},   # Input message for the agent
        {'configurable': {"thread_id": "1"}},                # Thread ID: same ID = same conversation memory
        stream_mode="messages"                               # Stream token-by-token message chunks
    )

    # Create a chat bubble for the AI's reply
    ai_container = st.chat_message("ai")
    with ai_container:
        space = st.empty()          # Placeholder that we keep overwriting as text streams in

        message = ""                # Accumulates the full reply text

        # Loop over each streamed chunk
        for chunk in resp:
            message += chunk[0].content     # chunk[0] is the message piece; append its text
            space.write(message)            # Update the placeholder to show the growing reply

        # Save the finished AI reply to history for future reruns
        st.session_state.history.append({"role": "ai", "content": message})
