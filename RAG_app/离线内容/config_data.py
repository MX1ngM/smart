
md5_path = 'md5.text'  # 本目录下的md5.text文件


# chroma
collection_name = 'ChemData_rag'
persist_directory = './chroma_db'


# split
chunk_size = 1000
chunk_overlap = 100
separators = ['\n\n',',','.','!','?','，','。'' ','','？','!']
max_char_spliter = 1000

similar_chunks = 1

chat_model_name = 'qwen3-max'

session_config = {
    "configurable": {
        "session_id": "user001"
    }
}