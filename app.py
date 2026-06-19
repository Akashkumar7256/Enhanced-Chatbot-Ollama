from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_community.llms import Ollama
import streamlit as st
import os

from dotenv import load_dotenv
load_dotenv()

os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
os.environ["LANGCHAIN_TRACING_V2"] = "true"
os.environ["LANGCHAIN_PROJECT"] = "Q&A Chatbot with OLLAMA"

prompt = ChatPromptTemplate.from_messages(
    [
        ("system", "You are a helpful assistant.Please answer the following question."),
        ("user", "Question: {question}")
    ]
)

def generate_response(question, engine, temperature, max_tokens):
    llm = Ollama(
        model=engine,
        temperature=temperature,
    )

    output_parser = StrOutputParser()
    chain = prompt | llm | output_parser
    answer = chain.invoke({"question": question})
    return answer


engine = st.sidebar.selectbox(
    "Select Ollama Model:",
    ["mistral", "llama3.1"]
)

temperature = st.sidebar.slider("Temperature", min_value=0.0, max_value=1.0, value=0.7)
max_tokens = st.sidebar.slider("Max Tokens", min_value=50, max_value=300, value=150)

st.title("Enhanced Chatbot with Ollama")
st.write("Go ahead and ask your question")
user_input = st.text_input("Your Question:")

if user_input:
    if not engine:
        st.error("Please enter your Ollama model in sidebar.")
    else:
        response = generate_response(
            user_input,
            engine,
            temperature,
            max_tokens
        )
        st.write(response)
else:
    st.write("Please enter a question to get started")