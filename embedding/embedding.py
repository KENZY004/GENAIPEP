import contextlib
from dotenv import load_dotenv
load_dotenv()
# pyrefly: ignore [missing-import]
from langchain_openai import ChatOpenAIEmbeddings
embeddings=ChatOpenAIEmbeddings(model_name="text-embeddings-3-small", dimensions=64)

vector=embeddings.embed_query("You are learning GEN AI and you are a beginner")
print(vector)
# print(len(vector))

texts=["You are learning GEN AI ", "python is a programming language"]
vector=embeddings.embed_documents(texts)
print(vector)