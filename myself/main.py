from typing import List, Dict, Optional
from datetime import datetime
import json
import os
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv() 

class ConversationManager:
    """对话管理器"""

    def __init__(self, max_history:int = 10, max_tokens: int = 18980):
        self.messages: List[Dict[str,str]] = []
        #一个字典的列表

        self.max_history = max_history

        self.max_tokens = max_tokens

        self.metadata = {
            'created_at': datetime.now().isoformat(),
            'total_exchanges': 0
        }

    def add_message(self, role: str, content: str, metadata: Optional[Dict] = None):

        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat(),
        }

        if metadata:
            message['metadata'] = metadata

        self.messages.append(message)

        if role == 'user':
            self.metadata['total_exchanges'] += 1

        self.__cleanup_history()

    
    def __cleanup_history(self):

        system_messages = [msg for msg in self.messages if msg['role'] == 'system']
        other_messages = [msg for msg in self.messages if msg['role'] != 'system']

        if len(other_messages) > self.max_history:
            other_messages = other_messages[-self.max_history:]

        while self._estimate_tokens(system_messages + other_messages) > self.max_tokens and other_messages:
            other_messages.pop(0)
        
        self.messages = system_messages + other_messages

    def _estimate_tokens(self, messages: List[Dict[str,str]]) -> int:

        total_text = ' '.join([msg['content'] for msg in messages])
        chinese_chars = len([c for c in total_text if '\u4e00' <= c <= '\u9fff'])
        other_chars = len(total_text) - chinese_chars
        return int(chinese_chars /1.5 + other_chars / 4)
        #粗略估计token数

    def get_messages(self) -> List[Dict[str,str]]:

        return [{'role': msg['role'], 'content': msg['content']} for msg in self.messages]
    
    def save_to_file(self, filename: str):

        data = {
            'metadata': self.metadata,
            'messages': self.messages
        }
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def load_from_file(self, filename: str):

        with open(filename, 'r', encoding='utf-8') as f:
            data = json.load(f)
            self.metadata = data.get('metadata', {})
            self.messages = data.get('messages', [])



###主程序###
def main():
    client = OpenAI(

        api_key=os.getenv("DASHSCOPE_API_KEY"),
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",

    )

    conversation= ConversationManager()
    history_file = "conversation_history.json"

    # 在创建新对话之前，尝试加载历史记录
    should_load = input("你想要加载历史对话吗? (Y/n): ")
    load_succesfully = False
    if should_load.lower() != 'n':
        try:
            conversation.load_from_file(history_file)
            print(f"成功从 '{history_file}' 加载历史对话。")
            load_succesfully = True

        except FileNotFoundError:
            print("未找到历史对话文件，将开始新对话。")

    if not load_succesfully:
        initial_system_message = "You are a helpful assistant."        
        conversation.add_message('system', initial_system_message) 

    choose_model = input("\n欢迎使用阿里云qwen3大模型，请输入你要调用的模型(qwen-max/qwen-plus/qwen-coder/qwen-flash):")
    print(f'\n欢迎使用阿里云{choose_model}大模型')
    print("特殊命令: /history (查看历史), exit (退出)")

    while True:
        usermessage = input("User:")
        #print(usermessage)

        if usermessage.lower() == "exit":
            conversation.save_to_file("conversation_history.json")
            print(f"对话已保存到 '{history_file}'。")
            bull2 = input("你想要report bug或者建议吗?(Y/n): ")
            if bull2.lower() != 'n' :
                feedback = input("请输入文本: ")
                with open('feedback.txt', 'w', encoding='utf-8') as f:
                    f.write(feedback)
                print("你的反馈已保存到feedback.txt中。")
            break

        elif usermessage.lower() == "/history":
            print("历史对话:")
            for msg in conversation.get_messages():
                print(f"{msg['role']}: {msg['content']}")
            print("----- 以上是历史对话 -----")

        else:
            conversation.add_message('user', usermessage)

            completion = client.chat.completions.create(
                # 模型列表：https://help.aliyun.com/zh/model-studio/getting-started/models
                #qwen-max/plus/flash/coder
                model = choose_model, 
                messages = conversation.get_messages()
            )

            response = completion.choices[0].message.content
            print(f'assistant: {response}')
            conversation.add_message('assistant', response)

if __name__ == "__main__":
    main()