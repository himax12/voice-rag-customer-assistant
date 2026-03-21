import sys
import traceback

try:
    from voice_rag_assistant.rag_graph import setup_stateful_rag
    setup_stateful_rag()
    print('RAG Setup OK')
except Exception as e:
    with open("c:\\Users\\ghima\\OneDrive\\Documents\\Desktop\\]work\\OPENSOURCE\\voice-rag-customer-assistant\\error.log", "w") as f:
        traceback.print_exc(file=f)
    print("Error saved to error.log")
