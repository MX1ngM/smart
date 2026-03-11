# 实现知识库的基础功能 三个函数
import os
import config_data as config
import hashlib
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from datetime import datetime

def check_md5(md5_str:str):
    if not os.path.exists(config.md5_path):
        open(config.md5_path,'w',encoding = 'utf-8').close()  # 以w来打开，如果不存在自动建立
        return False # md5未处理过
    else:
        for line in open(config.md5_path,'r',encoding='utf-8').readlines():
            line = line.strip() # 处理前后的空格和回车
            if line == md5_str:
                return True # 处理了
        return False  # 没有处理过
# 检查传入的md5字符串是否已经处理过

def save_md5(md5_str : str):
    with open(config.md5_path,'a',encoding='utf-8') as f:  # 这里的a是append添加，如果写成w ，会直接覆盖
        f.write(md5_str + '\n')

# 将传入的md5记录到文件内部保存，下一次可以得到


def get_str_md5(input_str : str,encoding='utf-8'):
    # 先把文件转化为二进制文件bytes类型才能传入hashlib
    str_bytes = input_str.encode(encoding=encoding)

    md5_obj = hashlib.md5() # 创建对象
    md5_obj.update(str_bytes) # 更新md5的内容
    md5_hex = md5_obj.hexdigest()  # 转化为16位的、

    return md5_hex

# 将传入的字符串转化为str


class KnowledgeBase_service():
    def __init__(self):
        # 文件夹存在跳过，不存在则创建
        os.makedirs(config.persist_directory,exist_ok=True)
        self.chroma = Chroma(  # 向量数据库对象
            collection_name = config.collection_name,
            embedding_function = DashScopeEmbeddings(model = 'text-embedding-v4'),
            persist_directory = config.persist_directory # 数据库的本地存储文件夹
        )

        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size = config.chunk_size,  # 分割后的每个文本段的最大长度
            chunk_overlap = config.chunk_overlap,  # 分割之后的连续文本段之间的字符重叠数量
            separators = config.separators,  # 自然段落分割的符号
            length_function= len        # 长度统计的依据是python自带的len长度统计工具
        )

# 将传入的字符串进行向量化，存入向量数据库当中
    def upload_by_str(self,data:str,filename):
        # 先拿到md5值
        md5_hex = get_str_md5(data)
        if check_md5(md5_hex):
            return "[跳过]内容已经存在知识库当中"
        if len(data) > config.max_char_spliter:
            knowledge_chunks = self.spliter.split_text(data)  # split.text返回的是[str]
        else:
            knowledge_chunks = [data]


        metadata = {
            'source' : filename,
            'create_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'operator': '小马',
        }
        self.chroma.add_texts(
            texts = knowledge_chunks,
            metadatas = [metadata for _ in knowledge_chunks]
        )

        save_md5(md5_hex)
        return '[成功]内容成功载入向量库'



