from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda, RunnableWithMessageHistory
import vector_store
from langchain_community.embeddings import DashScopeEmbeddings
import config_data as config
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.documents import Document
from langchain_community.chat_models.tongyi import ChatTongyi
from chat_history_store import get_history

def print_prompt(prompt):
    print("=" * 20)
    print(prompt.to_string())
    print("=" * 20)
    return prompt

class RAGservice(object):
    def __init__(self):
        self.vector_service = vector_store.VectorStoreService(
            embedding = DashScopeEmbeddings(model = 'text-embedding-v4',
                                            )
        )

        self.prompt_template = ChatPromptTemplate.from_messages(
            [
                ("system","以我给你提供的参考资料为主,简洁高效的回答用户提出的问题,参考资料:{context}"),
                ("system","并且我提供的用户对话历史记录如下:"),
                MessagesPlaceholder("history"),
                ("user","请回答用户的提问: {input}")
            ]
        )

        self.chat_model = ChatTongyi(model = config.chat_model_name)


        self.chain = self.__get_chain()


    def __get_chain(self):
        retriever = self.vector_service.get_retriever()

        def format_document(docs: list[Document]):
            if not docs:
                return "无相关参考资料"

            formatted_str = ""
            for doc in docs:
                formatted_str += f"文档片段:{doc.page_content}\n文档元数据据: {doc.metadata}\n\n"

            return formatted_str

        def format_for_retriever(value):
            return value["input"]

        def format_for_template(value):
            new_value = {}
            new_value['input'] = value['input']['input']
            new_value['context'] = value['context']
            new_value['history'] = value['input']['history']
            return new_value

        chain = (
            {
                "input" : RunnablePassthrough(),
                "context" : RunnableLambda(format_for_retriever) | retriever | format_document
            } | RunnableLambda(format_for_template) | self.prompt_template | print_prompt | self.chat_model | StrOutputParser()
        )

        conversation_chain = RunnableWithMessageHistory(
            chain,
            get_history,
            input_messages_key="input",
            history_messages_key = "history"
        )



        return conversation_chain  # 增强链的invoke必须是字典


"""
测试
if __name__ == '__main__':
    # session id的配置  一个固定写法
    session_config = {
        "configurable":{
            "session_id" : "user001"
        }
    }
    res = RAGservice().chain.invoke({"input":"不同物质的性质有什么区别"} , session_config)
    print(res)
"""