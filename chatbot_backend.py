from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
import os

# Load environment variables
load_dotenv()

# Get Google API Key
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if not GOOGLE_API_KEY:
    raise ValueError("❌ GOOGLE_API_KEY not found in .env file")

# Use a valid Gemini model
llm = ChatGoogleGenerativeAI(
    model="gemini-1.5-pro-latest",  # ✅ This works in v1beta
    google_api_key=GOOGLE_API_KEY,
    temperature=0.7,
)

class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def chat_node(state: ChatState):
    messages = state["messages"]
    response = llm.invoke(messages)
    return {"messages": [response]}

# Checkpointer
checkpointer = InMemorySaver()

graph = StateGraph(ChatState)
graph.add_node("chat_node", chat_node)
graph.add_edge(START, "chat_node")
graph.add_edge("chat_node", END)

chatbot = graph.compile(checkpointer=checkpointer)


# CONFIG = {'configurable': {'thread_id': 'thread-1'}}


# response = chatbot.invoke(
#             {'messages': [HumanMessage(content="hi , my name is krishna ")]},
#             config=CONFIG,
#         #     stream_mode='messages'
#         )

# print(chatbot.get_state(config=CONFIG).values['messages'])
