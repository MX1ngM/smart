"""pip install streamlit
cmd cd 根目录路径 > streamlit run app_file_uploader.py
streamlit run app_file_uploader.py
"""
from knowledge_base import KnowledgeBase_service
import streamlit as st
import time

st.title("本地私有化化学知识库 MXM")
uploader = st.file_uploader(
    "请上传支持的文件(docx,txt,json,zip,pdf,xlsx,ppt,doc)",
    type = ['txt','docx','pdf','zip','x  lsx','json','doc','ppt'],
    accept_multiple_files = False  # 支持多文件传入
)

# st.-----都可以显示出来


st.session_state["counter"] = 0 # 默认为一个空字典，防止状态的丢失
st.session_state["service"] = KnowledgeBase_service()

if uploader:
    # 提取文件的信息
    file_name = uploader.name
    file_type = uploader.type
    file_size = uploader.size / 1024  # KB

    st.subheader(f'文件名：{file_name}')  # 二级标题subheader
    st.write(f'文件类型：{file_type} , 文件大小：{file_size:.2f} KB')  # .2f控制精度为浮点数后两位

    text = uploader.getvalue() # 获取内容getvalue
    try:  # 优先utf-8解码 其次可以是GBK
        text = text.decode('utf-8')
    except UnicodeDecodeError:
        text = text.decode('GBK',errors = 'replace')


    result = st.session_state["service"].upload_by_str(text,file_name)
    st.spinner('载入知识库中。。。。')  # 代码上传过程中转圈
    time.sleep(1)
    st.write(result)


