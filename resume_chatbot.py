import streamlit as st
from chatbot_backend import chatbot
from langchain_core.messages import HumanMessage
import uuid

def generate_unique_id():
    return str(uuid.uuid4())

def add_thread(thread_id):
    if 'chat_threads' not in st.session_state:
        st.session_state['chat_threads'] = []
    if thread_id not in st.session_state['chat_threads']:
        st.session_state['chat_threads'].append(thread_id)

def reset_chat():
    st.session_state['thread_id'] = generate_unique_id()
    add_thread(st.session_state['thread_id'])
    st.session_state['message_history'] = []

def load_conversation(thread_id):
    # Load conversation history for a specific thread
    return chatbot.get_state(config={'configurable': {'thread_id': thread_id}}).values['messages']

# Initialize session state
if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_unique_id()

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = []

add_thread(st.session_state['thread_id'])

# Sidebar
st.sidebar.title("Resume Chatbot using LangChain")
if st.sidebar.button("New Chat"):
    reset_chat()

CONFIG = {'configurable': {'thread_id': st.session_state['thread_id']}}

# Display message history
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

# User input
user_input = st.chat_input('Type here')

if user_input:
    st.session_state['message_history'].append({'role': 'user', 'content': user_input})
    with st.chat_message('user'):
        st.text(user_input)

    with st.chat_message('assistant'):
        collected_chunks = []
        placeholder = st.empty()
        for message_chunk, metadata in chatbot.stream(
            {'messages': [HumanMessage(content=user_input)]},
            config=CONFIG,
            stream_mode='messages'
        ):
            collected_chunks.append(message_chunk.content)
            placeholder.markdown("".join(collected_chunks))

        ai_message = "".join(collected_chunks)

    st.session_state['message_history'].append({'role': 'assistant', 'content': ai_message})

# Show all threads in sidebar
st.sidebar.subheader("Chat Threads")
for thread in st.session_state['chat_threads']:
    if st.sidebar.button(f"Thread ID: {thread}"):
        st.session_state['thread_id'] = thread
        messages = load_conversation(thread)

        temp_msg=[]

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role= 'user'
            else:
                role = 'assistant'

            temp_msg.append({'role': role, 'content': msg.content})

        st.session_state['message_history'] = temp_msg
        
