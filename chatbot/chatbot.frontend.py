import streamlit as st

if 'message_history' not in st.session_state:
    st.session_state['message_history'] = []

message_history = st.session_state['message_history']

for message in message_history:
    if message["role"]=="user":
        with st.chat_message("user"):
            st.text(message["content"])
    else:
        with st.chat_message("assistant"):
            st.text(message["content"])

# with st.chat_message("user"):
#     st.write("Hello, how are you?")

# with st.chat_message("assistant"):
#     st.write("I'm good, thank you! How can I assist you today?")    

user_input = st.chat_input("Type your message here...")    

if user_input:

    message_history.append({"role":"user","content":user_input})

    with st.chat_message("user"):
        st.text(user_input)

    message_history.append({"role":"assistant","content":user_input})    

    with st.chat_message("assistant"):
        st.text(user_input)