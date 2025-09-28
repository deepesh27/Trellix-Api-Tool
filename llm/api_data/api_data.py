import os
import streamlit as st
from langchain_google_vertexai import ChatVertexAI, VertexAIEmbeddings
import pandas as pd
from langchain_experimental.agents import create_pandas_dataframe_agent


# ===================== CONFIG =====================
GCP_KEY_PATH = 'C:/Users/cdaauto/Desktop/vertex ai creds/svc-hackathon-prod64-566e2014d412.json'
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GCP_KEY_PATH

@st.cache_data
def load_dataframe(path):
    return pd.read_excel(path, engine='openpyxl')


@st.cache_resource
def get_llm():
    """Initializes and returns the ChatVertexAI LLM instance."""
    # Using the exact configuration specified by the user
    return ChatVertexAI(
        model_name="gemini-2.5-flash",
        temperature=0.0,
        max_output_tokens=None,
        max_retries=5
    )

def parse_output_from_llm(context):
    prompt = f"""
       You are an expert in formatting the data, based on the given context.
       Format the data, make sure if multiple items are present you present them in list
       in nice format.
       
    
       ####### context data
       {context}
       """
    llm = get_llm()
    response = llm.invoke(prompt)
    return response.content.strip();


def chat_with_vertex_ai(user_input, chat_history):


    global llm
    global response
    global agent

    # Load the data frame from excel
    file_name = 'agentdeploymenturls.xlsx'
    path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..','..', 'output', file_name))
    print ('Absolute path is ' + str(path))
    df = load_dataframe(path)
    # print((df.head()))


    if 'agent' not in st.session_state:
        # ---- Configure Vertex AI Chat model ----
        llm = get_llm()

        # Create agent that can reason over DataFrame
        agent = create_pandas_dataframe_agent(
            llm=llm,
            df=df,
            verbose=True,
            allow_dangerous_code=True
            # handle_parsing_errors=True
        )
        st.session_state.agent = agent
    else:
        agent = st.session_state.agent

    question = user_input
    response = None

    try:
        response = agent.invoke({'input': question})
        agent_output =  response.get('output', '').strip()

        if agent_output:
            parsed_output = parse_output_from_llm(agent_output)
            return parsed_output
        else:
            return "I did not receive a clear answer from the data agent. Please try a different query."

    except Exception as e:

        if response:
            prompt = f"""
                   You are an expert in formatting the data, just format it.
                   If the context data contains multiple objects or elements make sure they are in new line. 
                   
                   ####### context data
                   {response.get('output').strip()}
                   """
            llm = get_llm()
            response = llm.invoke(prompt)
            return response.content.strip()


# ===================== STREAMLIT APP =====================
# Application loads here

st.set_page_config(page_title="Trellix Intelligent Chat Assistance", layout="wide")
st.title("🧩 Trellix API Data Chat Assistance")

with st.sidebar:
    if st.button("🧹 Clear conversation"):
        st.session_state.chat_history = []
        st.rerun()


# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display chat history in a scrollable container
chat_container = st.container()

# Chat input always visible at bottom using a form
with st.form(key="chat_form", clear_on_submit=True):
    # Below input is for text input which does not supports shift + enter
    #user_input = st.text_input("Ask a question:", placeholder="Type your question here...")

    user_input = st.text_area(
        "Ask a question:",
        placeholder="Type your question here...",
        height=100
    )
    submit_button = st.form_submit_button("Send")

if submit_button and user_input.strip():
    with st.spinner("Thinking..."):
        answer = chat_with_vertex_ai(user_input, st.session_state.chat_history)
        st.session_state.chat_history.append((user_input, answer))

with chat_container:
    for i, (user_q, bot_a) in enumerate(st.session_state.chat_history):
        st.markdown(f"**You:** {user_q}")
        st.markdown(f"**Assistant:** {bot_a}")
        st.markdown("---")