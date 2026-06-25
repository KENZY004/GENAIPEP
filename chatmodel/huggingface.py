from dotenv import load_dotenv
load_dotenv()

from langchain_huggingface import ChatHuggingFace , HuggingFaceEndpoint

# Define the model
llm = HuggingFaceEndpoint(
    repo_id="deepseek-ai/DeepSeek-V4-Flash",
    temperature=0.7
    # max_new_tokens=1024
)

model=ChatHuggingFace(llm=llm)

res=model.invoke("roast me in 5 lines!")
print(res.content)
