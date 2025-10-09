from typing import List, Dict, Optional
from datetime import datetime
import json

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

    def add_mesasge(self, role: str, content: str, metadata: Optional[Dict] = None):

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

        while self.__estimate_tokens(system_messages + other_messages) > self.max_tokens and other_messsages:
            other_messages.pop(0)
        
        self.messages = system_messages + other_messages

    def __estimate_tokens(self, messages: List[Dict[str,str]]) -> int:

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









        if user_id not in self.conversations:
            self.conversations[user_id] = []
        self.conversations[user_id].append(message)

    def get_conversation(self, user_id):
        return self.conversations.get(user_id, [])

    def clear_conversation(self, user_id):
        if user_id in self.conversations:
            del self.conversations[user_id]