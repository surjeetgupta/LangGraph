from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated,List
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
load_dotenv()

llm=ChatGroq(model="llama-3.1-8b-instant")

class ChatState(TypedDict):
    messages:Annotated[List[BaseMessage],add_messages ] #with reducer function to append along with the prvious coontent of the messages list

    