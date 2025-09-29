from typing import List, TypedDict
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langgraph.graph import StateGraph, END
# We need to re-import the building blocks
from voice_rag_assistant.rag_pipeline import load_and_chunk_documents, create_vector_store, create_rag_chain

# --- 1. Define the State for our Graph ---
class AgentState(TypedDict):
    question: str
    chat_history: List[BaseMessage]
    documents: List[str]
    generation: str

# --- 2. Define the Nodes of the Graph ---

def format_chat_history(chat_history: List[BaseMessage]) -> str:
    """A helper function to format the chat history into a readable string."""
    formatted_history = []
    for msg in chat_history:
        if isinstance(msg, HumanMessage):
            formatted_history.append(f"User: {msg.content}")
        elif isinstance(msg, AIMessage):
            formatted_history.append(f"Assistant: {msg.content}")
    return "\n".join(formatted_history)

def retrieve_documents(state: AgentState):
    """
    Node to retrieve documents from the vector store based on the question.
    """
    print("---RETRIEVING DOCUMENTS---")
    question = state["question"]
    retriever = RAG_RESOURCES["retriever"]
    documents = retriever.get_relevant_documents(question)
    doc_contents = [doc.page_content for doc in documents]
    return {"documents": doc_contents}

def generate_answer(state: AgentState):
    """
    Node to generate an answer using the LLM, considering the question,
    retrieved documents, and conversation history.
    """
    print("---GENERATING ANSWER---")
    question = state["question"]
    documents = state["documents"]
    chat_history = state["chat_history"]
    rag_chain = RAG_RESOURCES["rag_chain"]
    
    # --- THE FIX IS HERE ---
    # We now format the chat history before passing it to the model.
    formatted_history = format_chat_history(chat_history)
    
    result = rag_chain.invoke({
        "question": question,
        "context": "\n\n".join(documents),
        "chat_history": formatted_history # Pass the clean, formatted string
    })
    generation = result['text']
    # --- END OF FIX ---
    
    return {"generation": generation}

# --- 3. Build and Compile the Graph ---
RAG_RESOURCES = {}

def build_agent_graph():
    """
    Builds and compiles the LangGraph agent.
    """
    workflow = StateGraph(AgentState)
    workflow.add_node("retrieve", retrieve_documents)
    workflow.add_node("generate", generate_answer)
    workflow.set_entry_point("retrieve")
    workflow.add_edge("retrieve", "generate")
    workflow.add_edge("generate", END)
    agent = workflow.compile()
    print("✅ LangGraph agent compiled successfully.")
    return agent

def setup_stateful_rag():
    """
    Sets up all necessary components: vector store, LLM, and the compiled graph.
    """
    print("---INITIALIZING STATEFUL RAG AGENT---")
    chunked_docs = load_and_chunk_documents()
    vector_store = create_vector_store(chunked_docs)
    rag_chain = create_rag_chain(vector_store)
    
    RAG_RESOURCES["retriever"] = vector_store.as_retriever()
    RAG_RESOURCES["rag_chain"] = rag_chain
    
    return build_agent_graph()

