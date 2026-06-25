from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
# Groq
from langchain_groq import ChatGroq

# Mistral
from langchain_mistralai import ChatMistralAI
from langchain.chat_models import init_chat_model #alternative way to do so(method 2)

load_dotenv()

# OpenAI
# openai_model = ChatOpenAI(
#     model="gpt-4o-mini"
# )

# response = openai_model.invoke("Hi ChatGPT")
# print("OpenAI:")
# print(response.content)

# print("-" * 50)

# Gemini
# gemini_model = ChatGoogleGenerativeAI(
#     model="gemini-2.5-flash"
# )

# response = gemini_model.invoke("Hi Gemini")
# print("Gemini:")
# print(response.content)

# model=init_chat_model(model="groq:openai/gpt-oss-120b")
# response=model.invoke("Tell me about LPU")
# print("Groq:")
# print(response.content)

model=ChatMistralAI(model="mistral-small-2603", temperature=0.9)
res=model.invoke("roast me in 5 lines!")
print(res.content)