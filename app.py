import streamlit as st

st.title("Notes Assistant")
st.write("Hello! Ask me about your lecture notes. (Coming soon...)")

question = st.text_input("Your question:")
if question:
    st.write(f"You asked: {question}")

