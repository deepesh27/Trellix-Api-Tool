import os
import yaml
import json
import streamlit as st
from pprint import pprint
from langchain_google_vertexai import ChatVertexAI, VertexAIEmbeddings
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter, RecursiveJsonSplitter
from langchain_community.vectorstores import FAISS

# ===================== CONFIG =====================
GCP_KEY_PATH = 'C:/Users/cdaauto/Desktop/vertex ai creds/svc-hackathon-prod64-566e2014d412.json'
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GCP_KEY_PATH

SPEC_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), 'specs'))
VECTOR_DB_FOLDER = os.path.abspath(os.path.join(os.path.dirname(__file__), 'vector_db'))


# ===================== EXTRACT METADATA =====================


# ===================== HELPERS =====================
@st.cache_resource
def load_vector_store():
    print('spec folder : ' + SPEC_FOLDER)
    print('db folder : ' + VECTOR_DB_FOLDER)
    embeddings = VertexAIEmbeddings(model_name='gemini-embedding-001')
    if os.path.exists(VECTOR_DB_FOLDER):
        return FAISS.load_local(VECTOR_DB_FOLDER, embeddings, allow_dangerous_deserialization=True)

    # Build new vector DB
    spec_files = [
        os.path.join(root, file)
        for root, _, files in os.walk(SPEC_FOLDER)
        for file in files if file.endswith(('.yaml', '.yml'))
    ]

    raw_documents = []

    for spec_file in spec_files:
        with open(spec_file, 'r', encoding='utf-8') as file:
            try:
                # Step 1: `yaml.safe_load` correctly converts the file to a Python object.
                # This is the data we need to process.
                data = yaml.safe_load(file)
                pprint('*****************************************')
                pprint(data['info']['title'])  # Optional: for debugging, shows the parsed Python object

                if not data:
                    continue

                # Temporary save the file
                with open('data_json.json', 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2)

                # Step 2: Store the Python object and its metadata.
                # We do NOT convert to a JSON string here.
                raw_documents.append({
                    "content": data,
                    "metadata":
                        {
                            'source': spec_file,
                            'api_name': data['info']['x-definition-name'].split('/')[-1]
                        }
                })

            except yaml.YAMLError as e:
                print(f"Error loading YAML file {spec_file}: {e}")
                continue

    # Step 3: Initialize the JSON splitter.
    json_splitter = RecursiveJsonSplitter(max_chunk_size=1000)

    # Step 4: Use `create_documents` with the raw Python objects.
    # The splitter handles the conversion to documents and intelligent chunking.
    # It expects a list of dictionaries, each containing a 'content' key with the raw data.
    chunks = json_splitter.create_documents(
        texts=[doc["content"] for doc in raw_documents],
        metadatas=[doc["metadata"] for doc in raw_documents]
    )

    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(VECTOR_DB_FOLDER)
    return vector_store


def chat_with_vertex_ai(user_input, vector_store, chat_history):
    # docs = vector_store.similarity_search(user_input, k=20)
    # context = "\n\n".join([doc.page_content for doc in docs])

    ## commented the above lines to improve the search

    retriever = vector_store.as_retriever(search_type='mmr',
                                          search_kwargs={'k': 20, 'fetch_k': 50, 'lambda_mult': 0.5})

    response = retriever.invoke(user_input)
    context = "\n\n".join([doc.page_content for doc in response])

    conversation = ""
    for u, a in chat_history:
        conversation += f"User: {u}\nAssistant: {a}\n"
    conversation += f"User: {user_input}\nAssistant:"

    prompt = f"""
    You are an expert in OpenAPI specifications. Answer the user's question based ONLY on the provided context.
    If the context is not sufficient to answer, ask a clarifying question to the user.
    Do not make up information.

    INSTRUCTIONS
    1) First you need to get the intent of the user about the API call i.e. you must know clearly from the chat 
    that which API user wanted to call.
    2) Once you have the api name, use the metadata 'api_name' which is associated with in the chunks.
    3) This will help you to find the correct chunks to anser the users question.
    If you are not sure about the API i.e. user is asking about which API then you can ask him about API details.
    4) These apis are adhering to the **JSON API Specification**. A sample example of this format is provided below.

    JSON API Example:
    ```json
    {{
      "links": {{
        "self": "[http://example.com/articles](http://example.com/articles)",
        "next": "[http://example.com/articles?page](http://example.com/articles?page)[offset]=2",
        "last": "[http://example.com/articles?page](http://example.com/articles?page)[offset]=10"
      }},
      "data": [{{
        "type": "articles",
        "id": "1",
        "attributes": {{
          "title": "JSON:API paints my bikeshed!"
        }},
        "relationships": {{
          "author": {{
            "links": {{
              "self": "[http://example.com/articles/1/relationships/author](http://example.com/articles/1/relationships/author)",
              "related": "[http://example.com/articles/1/author](http://example.com/articles/1/author)"
            }},
            "data": {{ "type": "people", "id": "9" }}
          }},
          "comments": {{
            "links": {{
              "self": "[http://example.com/articles/1/relationships/comments](http://example.com/articles/1/relationships/comments)",
              "related": "[http://example.com/articles/1/comments](http://example.com/articles/1/comments)"
            }},
            "data": [
              {{ "type": "comments", "id": "5" }},
              {{ "type": "comments", "id": "12" }}
            ]
          }}
        }},
        "links": {{
          "self": "[http://example.com/articles/1](http://example.com/articles/1)"
        }}
      }}],
      "included": [{{
        "type": "people",
        "id": "9",
        "attributes": {{
          "firstName": "Dan",
          "lastName": "Gebhardt",
          "twitter": "dgeb"
        }},
        "links": {{
          "self": "[http://example.com/people/9](http://example.com/people/9)"
        }}
      }}, {{
        "type": "comments",
        "id": "5",
        "attributes": {{
          "body": "First!"
        }},
        "relationships": {{
          "author": {{
            "data": {{ "type": "people", "id": "2" }}
          }}
        }},
        "links": {{
          "self": "[http://example.com/comments/5](http://example.com/comments/5)"
        }}
      }}, {{
        "type": "comments",
        "id": "12",
        "attributes": {{
          "body": "I like XML better"
        }},
        "relationships": {{
          "author": {{
            "data": {{ "type": "people", "id": "9" }}
          }}
        }},
        "links": {{
          "self": "[http://example.com/comments/12](http://example.com/comments/12)"
        }}
      }}]
    }}
    ```

    List of supported paths which we used to call the APIs are present in 
    data['paths'].keys()  # here data is the dictonary object

    Context from OpenAPI specs:
    {context}

    Conversation so far:
    {conversation}
    """

    llm = ChatVertexAI(
        model_name="gemini-2.5-flash",
        temperature=0.0,
        max_output_tokens=None,
        max_retries=5
    )
    response = llm.invoke(prompt)
    return response.content.strip()


# ===================== STREAMLIT APP =====================
st.set_page_config(page_title="Trellix Intelligent Chat Assistance", layout="wide")
st.title("🧩 Trellix API Specification Chat Assistance")

# >>> ADD (sidebar clear button) right after setting title
with st.sidebar:
    if st.button("🧹 Clear conversation"):
        st.session_state.chat_history = []
        st.rerun()
# <<< ADD

vector_store = load_vector_store()

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Display chat history in a scrollable container
chat_container = st.container()

# Chat input always visible at bottom using a form
with st.form(key="chat_form", clear_on_submit=True):
    user_input = st.text_input("Ask a question:", placeholder="Type your question here...")
    submit_button = st.form_submit_button("Send")

if submit_button and user_input.strip():
    with st.spinner("Thinking..."):
        answer = chat_with_vertex_ai(user_input, vector_store, st.session_state.chat_history)
        st.session_state.chat_history.append((user_input, answer))

with chat_container:
    for i, (user_q, bot_a) in enumerate(st.session_state.chat_history):
        st.markdown(f"**You:** {user_q}")
        st.markdown(f"**Assistant:** {bot_a}")
        st.markdown("---")
