from langchain.messages import AIMessage
import streamlit as st
from langchain_core.messages import BaseMessage,HumanMessage, ToolMessage
from backend import chatbot, retrieve_all_threads
import uuid # for generating unique thread ids for each chat session, if needed

########################################################UTILITY FUNCTION TO GENERATE UNIQUE THREAD IDS FOR CHAT SESSIONS########################################################
def generate_thread_id():
    return str(uuid.uuid4())

def reset_chat():
    thread_id=generate_thread_id() ## generate a new thread id for the new chat session
    st.session_state['thread_id']=thread_id ## update the thread id in session state
    add_threads(thread_id) ## add the new thread id to the list of chat threads in session state
    st.session_state['message_history']=[] ## reset the message history for the new chat session

def add_threads(thread_id):
    if thread_id not in st.session_state['chat_threads']:
       st.session_state['chat_threads'].append(thread_id) ## add the new thread id to the list of chat threads in session state

def reload_chat(thread_id):
    return chatbot.get_state(config={'configurable':{'thread_id': thread_id}}).values.get('messages', [])


########################################################SESSION STATE MANAGEMENT FOR CHAT HISTORY AND THREAD ID########################################################


if 'message_history' not in st.session_state: ## initialize message history in session state
    st.session_state['message_history'] = []

if 'thread_id' not in st.session_state:
    st.session_state['thread_id'] = generate_thread_id() ## generate a unique thread id for the chat session and store it in session state

if 'chat_threads' not in st.session_state:
    st.session_state['chat_threads'] = retrieve_all_threads() ## retrieve all existing chat threads from the database and store them in session state


add_threads(st.session_state['thread_id'])

##################################################SIDEBAR UI FOR CHAT HISTORY AND NEW CHAT BUTTON ###################################################################    

st.sidebar.title("Chatbot with LangGraph")

if st.sidebar.button("New Chat"):
    reset_chat() ## reset the chat session by generating a new thread id and clearing message history

st.sidebar.header("Chat History")

for thread_id in st.session_state['chat_threads']:
    if st.sidebar.button(thread_id) : ## create a button for each chat thread in the sidebar, clicking it will load the corresponding chat history
        st.session_state['thread_id']=thread_id ## update the thread id in session state to the selected thread id
        messages=reload_chat(thread_id) ## load the chat history for the selected thread id from session state

        temp_messages=[]

        for message in messages:
            if isinstance(message,HumanMessage):
                role="user"
            else:
                role="assistant"
            temp_messages.append({"role": role, "content": message.content})

        st.session_state['message_history']=temp_messages ## update the message history in session state with the loaded chat history for the selected thread id
        

######################################################################## MAIN CHAT UI ###################################################################

message_history = st.session_state['message_history']

for message in message_history:
    if message["role"]=="user":
        with st.chat_message("user"):
            st.text(message["content"])
    else:
        with st.chat_message("assistant"):
            st.text(message["content"])



user_input = st.chat_input("Type your message here...")   



##################################################resume chat feature in the chatbot : - ############################################################################

if user_input:
    # Show user's message
    st.session_state["message_history"].append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)

    CONFIG = {
        "configurable": {"thread_id": st.session_state["thread_id"]},
    }

    # Assistant streaming block
    with st.chat_message("assistant"):
        # Use a mutable holder so the generator can set/modify it
        status_holder = {"box": None}

        def ai_only_stream():
            for message_chunk, metadata in chatbot.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=CONFIG,
                stream_mode="messages",
            ):
                # Lazily create & update the SAME status container when any tool runs
                if isinstance(message_chunk, ToolMessage):
                    tool_name = getattr(message_chunk, "name", "tool")
                    if status_holder["box"] is None:
                        status_holder["box"] = st.status(
                            f"🔧 Using `{tool_name}` …", expanded=True
                        )
                    else:
                        status_holder["box"].update(
                            label=f"🔧 Using `{tool_name}` …",
                            state="running",
                            expanded=True,
                        )

                # Stream ONLY assistant tokens
                if isinstance(message_chunk, AIMessage):
                    yield message_chunk.content

        ai_message = st.write_stream(ai_only_stream())

        # Finalize only if a tool was actually used
        if status_holder["box"] is not None:
            status_holder["box"].update(
                label="✅ Tool finished", state="complete", expanded=False
            )

    # Save assistant message
    st.session_state["message_history"].append(
        {"role": "assistant", "content": ai_message}
    )
    