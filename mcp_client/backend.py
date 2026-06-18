from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_groq import ChatGroq
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.tools import tool
from dotenv import load_dotenv
import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

load_dotenv()

# -------------------
# 1. LLM
# -------------------
llm = ChatGroq(model="llama-3.1-8b-instant")

# -------------------
# 2. MCP Client
# -------------------

client=MultiServerMCPClient(
    {
        # "name_of_mcp_server1":{
        #     "transport ":"stdio/http",
        #     "command":"python tools_chatbot/tools.py",
        #     "args":[],
        # },
        "expense":{
            "transport":"http",
            "url":"https://splendid-gold-dingo.fastmcp.app/mcp",
        }
    }
)


tools = []
llm_with_tools = llm.bind_tools(tools)

# -------------------
# 3. State
# -------------------
class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]


async def build_graph():

    tools=await client.get_tools() ## retrieve tools from the MCP server to use in the ToolNode
    llm_with_tools = llm.bind_tools(tools) ## bind the retrieved tools to the LLM so it can call them when needed

    async def chat_node(state: ChatState):
        """LLM node that may answer or request a tool call."""
        messages = state["messages"]
        response = await llm_with_tools.ainvoke(messages)
        return {"messages": [response]}

    tool_node = ToolNode(tools)

    # conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)
    # checkpointer = SqliteSaver(conn=conn)

    graph = StateGraph(ChatState)
    graph.add_node("chat_node", chat_node)
    graph.add_node("tools", tool_node)

    graph.add_edge(START, "chat_node")

    graph.add_conditional_edges("chat_node",tools_condition)
    graph.add_edge('tools', 'chat_node')

    chatbot = graph.compile()

    return chatbot

async def main():
    chatbot=await build_graph()

    current_state={"messages":[HumanMessage(content="add an expense of 500 fro course on 10th nivember")]} ## initial state with a human message
    response=await chatbot.ainvoke(current_state)
    print("Bot:",response["messages"][-1].content)


if __name__=="__main__":
    asyncio.run(main())
