import streamlit as st
from langchain_google_vertexai import ChatVertexAI
import os
import pandas as pd
from langchain_experimental.agents import create_pandas_dataframe_agent
from pprint import pprint

# ---- Set environment variable for Google credentials ----
# Replace with your local path to service account key
GCP_KEY_PATH = 'C:/Users/cdaauto/Desktop/vertex ai creds/svc-hackathon-prod64-566e2014d412.json'
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GCP_KEY_PATH

# ---- Configure Vertex AI Chat model ----
llm = ChatVertexAI(
    model_name="gemini-2.5-flash",
    temperature=0.0,
    max_output_tokens=None,
    max_retries=5)

path = 'C:/Python_Code/mvision-epo-api-py/output/devices.xlsx'
df = pd.read_excel(path, engine='openpyxl')
print((df.head()))

# Create agent that can reason over DataFrame
agent = create_pandas_dataframe_agent(
    llm=llm,
    df=df,
    verbose=True,
    allow_dangerous_code=True,
    handle_parsing_errors=True
)
# Do we need here agent executor?
# question = 'Which tags are for protection workspace?'
question = 'What are the total number of devices?'
response = agent.invoke({'input' : question})
print(response.get('output'))



#
# # ---- Streamlit UI ----
# st.set_page_config(page_title="Vertex AI Chatbot")
# st.title("🤖 Vertex AI Chatbot")
#
# # Initialize chat history
# if "chat_history" not in st.session_state:
#     st.session_state.chat_history = []
#
# # Display chat history
# for msg in st.session_state.chat_history:
#     with st.chat_message(msg["role"]):
#         st.markdown(msg["content"])
#
# # Get user input
# prompt = st.chat_input("Ask something...")
# if prompt:
#     # Display user message
#     st.chat_message("user").markdown(prompt)
#     st.session_state.chat_history.append({"role": "user", "content": prompt})
#
#     # Get model response
#     with st.spinner("Thinking..."):
#         response = llm.invoke(prompt)
#
#     # Display model response
#     st.chat_message("assistant").markdown(response.content)
#     st.session_state.chat_history.append({"role": "assistant", "content": response.content})
