# src/voice_rag_assistant/rag_pipeline.py

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_huggingface import HuggingFacePipeline
from langchain_huggingface import HuggingFaceEmbeddings
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline

# This file now only contains the building blocks for our RAG system.

import os

def load_and_chunk_documents(directory_path=None):
    if directory_path is None:
        # Get the absolute path to the project root directory
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        directory_path = os.path.join(base_dir, 'knowledge_base')
        
    loader = DirectoryLoader(directory_path, glob="**/*.md", loader_cls=TextLoader, show_progress=True)
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    return text_splitter.split_documents(documents)

def create_vector_store(chunked_docs):
    embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    return FAISS.from_documents(documents=chunked_docs, embedding=embedding_model)

def create_rag_chain(vector_store):
    from transformers import AutoTokenizer, AutoModelForSeq2SeqLM, pipeline
    model_id = "google/flan-t5-base"
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    model = AutoModelForSeq2SeqLM.from_pretrained(model_id)
    # The trick: transformers recently dropped text2text-generation from SUPPORTED_TASKS.
    # We must use 'text-generation' but provide the Seq2SeqLM object exactly.
    pipe = pipeline("text-generation", model=model, tokenizer=tokenizer, max_new_tokens=512, model_kwargs={"temperature": 0.1})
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
    
    # Return the LCEL chain, which will be used inside the graph
    return prompt_template | local_llm | StrOutputParser()