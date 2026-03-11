# 向量检索
from langchain_chroma import Chroma
import config_data as config


class VectorStoreService(object):
    def __init__(self,embedding):
        self.embedding = embedding

        self.vector_store = Chroma(
            collection_name = config.collection_name,
            embedding_function = self.embedding,
            persist_directory = config.persist_directory

        )

    def get_retriever(self):
        return self.vector_store.as_retriever(serch_kwargs = {"k" : config.similar_chunks})
        # as_retriever 这个功能 提问向量化→向量检索→结果整理  as_retriever的核心功能



