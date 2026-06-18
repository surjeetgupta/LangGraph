from langgraph.graph import StateGraph,START,END
from typing import TypedDict,Annotated,List
from langchain_core.messages import BaseMessage,HumanMessage
from langchain_groq import ChatGroq
from langgraph.graph.message import add_messages
from dotenv import load_dotenv
load_dotenv()
from langgraph.checkpoint.memory import MemorySaver

llm=ChatGroq(model="llama-3.1-8b-instant")

checkpointer=MemorySaver()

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
