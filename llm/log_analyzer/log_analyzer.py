import os
import streamlit as st
from langchain_google_vertexai import ChatVertexAI
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import ConversationalRetrievalChain
from langchain.memory import ConversationBufferMemory
from langchain_community.vectorstores import FAISS
from langchain_google_vertexai import VertexAIEmbeddings
from dotenv import load_dotenv

# Load environment variables (e.g., your Vertex AI credentials)
load_dotenv()

# ===================== CONFIG =====================
# This path should be configured on your system or handled securely.
GCP_KEY_PATH = 'C:/Users/cdaauto/Desktop/vertex ai creds/svc-hackathon-prod64-566e2014d412.json'
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = GCP_KEY_PATH
VECTOR_DB_FOLDER = "log_db"
VECTOR_DB_FILE = "index.faiss"

# Set up the Streamlit page
st.set_page_config(page_title="Trellix Intelligent Chat Assistance", layout="wide")
st.title("🧩 Trellix Log Analyzer")


# --- Langchain Components Setup ---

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


@st.cache_resource
def get_embeddings():
    """Initializes and returns the VertexAI embeddings model."""
    # Using VertexAIEmbeddings as specified by the user
    return VertexAIEmbeddings(model_name='gemini-embedding-001')


def create_and_save_vector_store(text_chunks, embeddings):
    """
    Creates an in-memory vector store from text chunks and saves it to a folder.
    """
    if not text_chunks:
        return None

    try:
        if not os.path.exists(VECTOR_DB_FOLDER):
            os.makedirs(VECTOR_DB_FOLDER)

        # NON_AI
        vector_store = FAISS.from_texts(text_chunks, embeddings)

        # Save only if not already present
        index_path = os.path.join(VECTOR_DB_FOLDER, VECTOR_DB_FILE + ".faiss")
        if not os.path.exists(index_path):
            vector_store.save_local(folder_path=VECTOR_DB_FOLDER, index_name=VECTOR_DB_FILE)
        return vector_store
    except Exception as e:
        st.error(f"Failed to create or save vector store. Error: {e}")
        return None

@st.cache_resource
def load_vector_store(_embeddings):
    """Loads the vector store from the file system."""
    try:
        if os.path.exists(VECTOR_DB_FOLDER) and os.path.exists(
                os.path.join(VECTOR_DB_FOLDER, VECTOR_DB_FILE + ".faiss")):
            return FAISS.load_local(folder_path=VECTOR_DB_FOLDER, embeddings=embeddings, index_name=VECTOR_DB_FILE,
                                    allow_dangerous_deserialization=True)
        return None
    except Exception as e:
        st.error(f"Failed to load vector store from disk. Error: {e}")
        return None


def create_conversation_chain(vector_store, llm, memory):
    """Creates a conversational retrieval chain for Q&A."""
    if not vector_store:
        return None
    return ConversationalRetrievalChain.from_llm(
        llm=llm,
        retriever=vector_store.as_retriever(),          #Can be used better search alog here
        memory=memory
    )


# --- Main App Logic ---

def process_uploaded_file(uploaded_file, embeddings):
    """Handles file upload, text splitting, and vector store creation."""
    try:
        # Read the content of the uploaded log file as a string
        log_content = uploaded_file.read().decode("utf-8")

        # Split the log content into manageable chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=2000,
            chunk_overlap=200,
            length_function=len
        )
        text_chunks = text_splitter.split_text(log_content)

        # Create and save the vector store
        vector_store = create_and_save_vector_store(text_chunks, embeddings)
        if vector_store:
            st.session_state.vector_store = vector_store
            st.session_state.processing_complete = True
            st.success(f"Log file '{uploaded_file.name}' processed successfully! You can now ask questions.")
        else:
            st.session_state.processing_complete = False

    except Exception as e:
        st.error(f"An error occurred during processing: {e}")
        st.session_state.processing_complete = False


# --- UI Components ---

# File uploader
uploaded_file = st.sidebar.file_uploader("Upload your log file", type=["log", "txt"])

# Session state initialization
if "conversation" not in st.session_state:
    st.session_state.conversation = None
if "processing_complete" not in st.session_state:
    st.session_state.processing_complete = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "vector_store" not in st.session_state:
    st.session_state.vector_store = None
if "last_uploaded" not in st.session_state:
    st.session_state.last_uploaded = None
if st.sidebar.button("Clear Conversation"):
    st.session_state.chat_history = []
    st.session_state.conversation = None
    st.sidebar.success("Conversation cleared!")

# Check if a vector store already exists on disk
if os.path.exists(VECTOR_DB_FOLDER):
    embeddings = get_embeddings()
    st.session_state.vector_store = load_vector_store(embeddings)
    if st.session_state.vector_store:
        st.session_state.processing_complete = True
        st.sidebar.info("Vector store loaded from disk. You can chat now or upload a new file.")

# Handle file upload
if uploaded_file:
    if uploaded_file.name != st.session_state.last_uploaded:
        llm = get_llm()
        embeddings = get_embeddings()
        # Reset processing state for new upload
        st.session_state.processing_complete = False
        with st.spinner("Processing your log file... This may take a moment."):
            process_uploaded_file(uploaded_file, embeddings)
        st.session_state.last_uploaded = uploaded_file.name

# After processing (either from upload or disk load), set up the conversation chain
if st.session_state.vector_store and st.session_state.conversation is None:
    llm = get_llm()
    memory = ConversationBufferMemory(memory_key='chat_history', return_messages=True)
    st.session_state.conversation = create_conversation_chain(st.session_state.vector_store, llm, memory)

# --- Chat Interface ---
if st.session_state.processing_complete:
    st.markdown("---")
    st.subheader("Chat with your Log File")
    st.write("Ask questions about tenants, errors, or any other information in the logs.")

    # Display chat history
    for message in st.session_state.chat_history:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Handle user input
    user_query = st.chat_input("Ask a question about the logs...")
    if user_query:
        if st.session_state.conversation:
            # Display user message in chat message container
            st.session_state.chat_history.append({"role": "user", "content": user_query})
            with st.chat_message("user"):
                st.write(user_query)

            # Get response from the conversation chain
            with st.spinner("Analyzing logs..."):
                response = st.session_state.conversation({"question": user_query})

            # Display assistant response
            with st.chat_message("assistant"):
                st.write(response["answer"])
            st.session_state.chat_history.append({"role": "assistant", "content": response["answer"]})
        else:
            st.warning("Please upload and process a log file first.")

else:
    st.info("Please upload a log file on the left to begin.")