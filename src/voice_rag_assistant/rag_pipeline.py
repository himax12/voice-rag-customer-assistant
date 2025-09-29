# src/voice_rag_assistant/rag_pipeline.py

from langchain_community.document_loaders import DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain.prompts import ChatPromptTemplate
from langchain.chains import LLMChain
from langchain_huggingface import HuggingFacePipeline
from langchain_huggingface import HuggingFaceEmbeddings
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

# This file now only contains the building blocks for our RAG system.

def load_and_chunk_documents(directory_path='./knowledge_base'):
    loader = DirectoryLoader(directory_path, glob="**/*.md", show_progress=True)
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    return text_splitter.split_documents(documents)

def create_vector_store(chunked_docs):
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return FAISS.from_documents(documents=chunked_docs, embedding=embedding_model)

def create_rag_chain(vector_store): # Note: vector_store is no longer used here but kept for API consistency
    model_id = "google/flan-t5-large"
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
    pipe = pipeline("text2text-generation", model=model, tokenizer=tokenizer, max_length=512, temperature=0.1)
    local_llm = HuggingFacePipeline(pipeline=pipe)
    
    # New prompt that now includes a placeholder for chat history
    prompt_template = ChatPromptTemplate.from_template("""
You are an expert customer care assistant. Use the conversation history and the following context to answer the user's question.

Conversation History:
{chat_history}

Context:
{context}

Question:
{question}

Helpful Answer:""")
    
    # Return the LLMChain, which will be used inside the graph
    return LLMChain(llm=local_llm, prompt=prompt_template)