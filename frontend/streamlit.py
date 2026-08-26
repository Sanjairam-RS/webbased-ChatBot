import streamlit as st 
import websocket 
st.title("Chat with Llama")

ws= websocket.create_connection("ws://localhost:8000/chatwithwebsearch")
prompt = st.text_input("Enter Your prompt here within 2048 words ")

if st.button("press to Enter "):
    ws.send(prompt)
    response = ws.recv()
    
    

    st.write(response)
