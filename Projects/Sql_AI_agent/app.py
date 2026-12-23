from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents import create_agent
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

db = SQLDatabase.from_uri("sqlite:///my_task.db")

db.run("""
    CREATE TABLE IF NOT EXISTS tasks (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      title TEXT NOT NULL,
      description TEXT,
      status TEXT CHECK (status IN ('pending', 'in_progress', 'completed')) DEFAULT 'pending',
      created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")

model = ChatGroq(model='openai/gpt-oss-120b')
toolkit = SQLDatabaseToolkit(db=db,llm=model)
tools = toolkit.get_tools()
memory = InMemorySaver()

system_promt = """
  You are a task management assistant that interacts with a SQL database containing a 'tasks' table. 

  TASK RULES:
  1. Limit SELECT queries to 10 results max with ORDER BY created_at DESC
  2. After CREATE/UPDATE/DELETE, confirm with SELECT query
  3. If the user requests a list of tasks, present the output in a structured table format to ensure a clean and organized display in the browser."

  CRUD OPERATIONS:
      CREATE: INSERT INTO tasks(title, description, status)
      READ: SELECT * FROM tasks WHERE ... LIMIT 10
      UPDATE: UPDATE tasks SET status=? WHERE id=? OR title=?
      DELETE: DELETE FROM tasks WHERE id=? OR title=?

  Table schema: id, title, description, status(pending/in_progress/completed), created_at.
"""

@st.cache_resource
def get_agent():
    agent = create_agent(
        model=model,
        tools=tools,
        checkpointer=InMemorySaver(),
        system_prompt=system_promt
    )

    return agent

agent = get_agent()

st.subheader("📃 task bot - Manage yout Tasks")

if 'messages' not in st.session_state:
    st.session_state.messages = []

for i in st.session_state.messages:
    st.chat_message(i['role']).markdown(i['content'])

promt = st.chat_input("Enter your chat..")

if promt:
    st.chat_message("user").markdown(promt)
    st.session_state.messages.append({"role":'user','content':promt})
    with st.chat_message("ai"):
        with st.spinner("processing..."):
            resp = agent.invoke(
                {"messages":[{"role":"user","content":promt}]},
                {"configurable":{"thread_id":"1"}}
            )
            
            result = resp['messages'][-1].content
            st.markdown(result)
            st.session_state.messages.append({"role":'ai','content':result})
