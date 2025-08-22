import streamlit as st
from pathlib import Path
from langchain.agents import create_sql_agent
from langchain.sql_database import SQLDatabase
from langchain.agents.agent_types import AgentType
from langchain.callbacks import StreamlitCallbackHandler
from langchain.agents.agent_toolkits import SQLDatabaseToolkit
from sqlalchemy import create_engine
import sqlite3
from langchain_groq import ChatGroq
from langchain_community.utilities import SQLDatabase
from langchain.agents import AgentExecutor




st.set_page_config(page_title = "Langchain: Chat with SQL DB", page_icon="🦜")
st.title("🦜 Langchain: Chat with SQL DB")

LOCALDB= "USE_LOCALDB"
MYSQL="USE_MYSQL"

radio_opt = ["Use SQLite3 Database- student.db", "Connect to  your MYSQL Database"]

selected_opt = st.sidebar.radio(label="Choose the DB which you want to chat", options=radio_opt)

if radio_opt.index(selected_opt)== 1:
    db_uri=MYSQL
    mysql_host= st.sidebar.text_input("Provide MYSQL Host:")
    mysql_port = st.sidebar.text_input("Provide MYSQL Port:")
    mysql_user= st.sidebar.text_input("Provide MYSQL Username:")
    mysql_password= st.sidebar.text_input("Provide MYSQL Password:", type ="password")
    mysql_db = st.sidebar.text_input("Provide MYSQL Database:")

else:
    db_uri= LOCALDB

api_key = st.sidebar.text_input(label="Groq API Key", type="password")

if not db_uri:
    st.info("Please Enter the database info and uri")

if not api_key:
    # st.info("Please add Groq api key")
    st.warning("⚠️ Please add your Groq API Key in the sidebar.")
    st.stop()

llm = ChatGroq(groq_api_key= api_key, model_name= "Llama3-8b-8192", streaming=True)

@st.cache_resource(ttl="2h")
def configure_db(db_uri, mysql_host=None, mysql_port=None, mysql_user=None, mysql_password=None, mysql_db=None):
    # try:
        if db_uri ==LOCALDB:
            dbfilepath= (Path(__file__).parent/"student.db").absolute()
            print(dbfilepath)
            creator= lambda: sqlite3.connect(f"file:{dbfilepath}?mode=ro", uri = True)
            return SQLDatabase(create_engine("sqlite:///", creator= creator))
    
        elif db_uri ==MYSQL:
            if not(mysql_host and mysql_port and mysql_user and mysql_password and mysql_db):
                st.error("Please provide all MYSQL Connection Details.")
                st.stop()

            else:
                from urllib.parse import quote_plus
                encoded_password = quote_plus(mysql_password)
        
        return SQLDatabase(create_engine(f"mysql+mysqlconnector://{mysql_user}:{encoded_password}@{mysql_host}:{mysql_port}/{mysql_db}"))
    #     # Build connection string
    #         connection_url = f"mysql+mysqlconnector://{mysql_user}:{mysql_password}@{mysql_host}/{mysql_db}"

    #         # Test the connection
    #         engine = create_engine(connection_url)
    #         with engine.connect() as conn:
    #             conn.execute("SELECT 1")  # simple test query

    #         st.success("✅ Successfully connected to MySQL!")
    #         return SQLDatabase(engine)
    
    # except Exception as e:
    #     st.error(f"❌ Failed to connect to the database. Error: {str(e)}")
    #     st.stop()

    
if db_uri == MYSQL:
    db=configure_db(db_uri,mysql_host,mysql_port,mysql_user, mysql_password, mysql_db)

else:
    db=configure_db(db_uri)

toolkit = SQLDatabaseToolkit(db=db, llm=llm)

agent = create_sql_agent(
    llm =llm,
    toolkit = toolkit,
    verbose=True,
    agent_type =AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    handle_parsing_errors=True
)

if "messages" not in st.session_state or st.sidebar.button("Clear message history"):
    st.session_state["messages"]=[{"role":"assistant", "content":"How can I hep you?"}]


for msg in st.session_state.messages:
    st.chat_message(msg["role"]).write(msg["content"])

user_query=st.chat_input(placeholder="Ask anything from the database")

if user_query:
    st.session_state.messages.append({"role": "user", "content": user_query})
    st.chat_message("user").write(user_query)

    with st.chat_message("assistant"):
        streamlit_callback=StreamlitCallbackHandler(st.container())
        # from langchain.agents import AgentExecutor

        # agent_executor = AgentExecutor.from_agent_and_tools(
        #     agent=agent,
        #     tools=toolkit.get_tools(),
        #     verbose=True,
        #     handle_parsing_errors=True
        # )

        # response = agent_executor.invoke(
        #     {"input": user_query},
        #     config={"callbacks": [streamlit_callback]}
        # )

        response = agent.invoke(
            {"input": user_query},
            config={"callbacks": [streamlit_callback]},
        )


        st.session_state.messages.append({"role":"assistant","content":response})
        st.write(response)



    