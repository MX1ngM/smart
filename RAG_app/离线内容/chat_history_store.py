import os , json
from typing import Sequence
import config_data
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import message_to_dict, messages_from_dict, BaseMessage


# message_to_dict   BaseMessage 消息转化为(单个消息对象)转化为字典
# messages_from_dict 将[字典、字典.....]  -> [消息、消息.....]


def get_history(session_id):
    return FileChatMessageHistory(session_id, '../在线目录/chat_history')


class FileChatMessageHistory(BaseChatMessageHistory):
    def __init__(self,session_id,storage_path):
        self.session_id = session_id   # 会话id一个id对应一系列及逆行的操作或者对话内容或者其他 比如cookie
        self.storage_path = storage_path # 不同会话id下的存储文件所在路径
        self.file_path = os.path.join(self.storage_path,self.session_id)  # 把这两个路径一一对应起来

        # 确保文件夹存在
        os.makedirs(os.path.dirname(self.file_path),exist_ok = True)  # 如果不是True，会自己自动创建

    def add_messages(self, messages: Sequence[BaseMessage]) -> None:
            # 将传入的message存储到对应的已经存在的文件中去
        all_messages = list(self.messages)  # 已有的messages
        all_messages.extend(messages)   # 更新的messages

        # 将数据同步写入到本地的文件当中，类对象的写入是一对二进制，用BaseMessage_to_dict把它转为字典，接住json模块结尾json字符串写入本地
        # new_messages = []
        # for message in all_messages:
        #     d = message_to_dict(message)
        #     new_messages.append(d)

        new_messages = [message_to_dict(message) for message in all_messages]
            # 数据写入文件
        with open(self.file_path,'w',encoding='utf-8') as f:
            json.dump(new_messages,f)  # 把所有的new_messages转化为json写入 f 文件

    @property  # 装饰器把messages变为成员属性
    def messages(self) -> list[BaseMessage]:  # 获取消息
            # 当前文件内的[字典...]把它变成[BaseMessage]
        try :
            with open(self.file_path,'r',encoding='utf-8') as f:
                messages_data = json.load(f)  # 返回的是[字典]
                return messages_from_dict(messages_data)
        except FileNotFoundError:
            return []

    def clear(self) -> None:
        with open(self.file_path,'w',encoding='utf-8') as f:
            json.dump([],f) # 清空


# 当你需要清空历史记录时：执行
# if __name__ == '__main__':
#     history = get_history("user001")
#     history.clear()
