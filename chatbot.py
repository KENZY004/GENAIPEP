from dotenv import load_dotenv
load_dotenv()
from langchain_mistralai import ChatMistralAI

#two issues are here 1st short term memory and 2nd large context window and no roles are defined
messages=[] #for memory
print("_____________Welcome type->0 to exit from this application!_____________")
while True:
    prompt=input("You: ")
    messages.append(prompt)
    if prompt==0:
        break

    model=ChatMistralAI(model="mistral-small-2603", temperature=0.9)
    res=model.invoke(messages)
    messages.append(res.content)
    print("BOT: ",res.content)
    print(messages)