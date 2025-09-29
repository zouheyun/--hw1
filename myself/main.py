import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv() 

client = OpenAI(

    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",

)
print("欢迎使用阿里云通义千问大模型，输入内容后按回车键发送，输入exit退出")
while True:
    usermesage = input("User:")
    print(usermesage)
    if usermesage.lower() == "exit":
        break
    else:

        completion = client.chat.completions.create(
            # 模型列表：https://help.aliyun.com/zh/model-studio/getting-started/models
            model="qwen-flash", 
            messages=[
                {'role': 'system', 'content': 'You are a helpful assistant.'},
                {'role': 'user', 'content': usermesage}
            ]
        )
        print(completion.choices[0].message.content)