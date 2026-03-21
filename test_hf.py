from transformers import pipeline

try:
    print("Testing text2text-generation...")
    pipe1 = pipeline("text2text-generation", model="google/flan-t5-small")
    print("Success text2text-generation!")
except Exception as e:
    print(f"Error for text2text: {type(e).__name__} - {e}")

try:
    print("Testing text-generation...")
    pipe2 = pipeline("text-generation", model="google/flan-t5-small")
    print("Success text-generation!")
except Exception as e:
    print(f"Error for text: {type(e).__name__} - {e}")
