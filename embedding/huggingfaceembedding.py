from dotenv import load_dotenv
load_dotenv()
from langchain_huggingface import HuggingFaceEmbeddings
embeddings=HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
vector=embeddings.embed_query("You are learning GEN AI and you are a beginner")
print(vector)
print(len(vector))

texts=["Hello, im kenzy", "im a full stack web developer", "how are you"]
vector=embeddings.embed_documents(texts)
print(vector)