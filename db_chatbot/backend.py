from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated,List
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
load_dotenv()
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

llm=ChatGroq(model="llama-3.1-8b-instant")

connection_obj=sqlite3.connect("chatbot.db",check_same_thread=False) ## create a connection to the sqlite database, with check_same_thread=False to allow access from multiple threads if needed

checkpointer=SqliteSaver(conn=connection_obj)

class ChatState(TypedDict):
    messages:Annotated[List[BaseMessage],add_messages ] #with reducer function to append along with the prvious coontent of the messages list

def chat_node(state:ChatState)->ChatState:
   messages=state["messages"]
   response=llm.invoke(messages)  ## returns AIMessage object, NOT just .content
   return {"messages":[response]}


graph=StateGraph(ChatState)

graph.add_node("chat_node",chat_node)

graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)


chatbot=graph.compile(checkpointer=checkpointer)

checkpointer.list(None) ## list all checkpoints in the database to verify connection and checkpoint saving/loading functionality

def retrieve_all_threads():
    all_threads=set() ## use a set to store unique thread ids
    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id']) ## extract thread id from checkpoint config and add to the set
    return list(all_threads) ## convert the set back to a list before returning
