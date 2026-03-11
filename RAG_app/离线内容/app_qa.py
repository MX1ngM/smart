import streamlit as st
import config_data
from RAG import RAGservice

# 标题
st.title("化学知识库")
st.divider()  # 分隔符

# 页面最下方的用户输入栏
prompt = st.chat_input("输入你的问题吧......")

if "message" not in st.session_state:
    st.session_state["message"] = [{'role' : 'assistant' ,
                                    'context' : '您好，我是小马的私人助理，搭载着最智能的脑机接口，'
                                                                   '可以回答一切问题哦(但我其实是个化学家啦~)，'
                                                                   '有什么可以帮您？0v0'}]

if 'rag' not in st.session_state:
    st.session_state['rag'] = RAGservice()



for message in st.session_state["message"]:
    st.chat_message(message['role']).write(message['context'])

if prompt:
    # 提问显示出来
    ai_res_list = []
    st.chat_message("user").write(prompt)
    st.session_state["message"].append({'role' : 'user' , 'context' : prompt})
    with st.spinner("正在检索化学知识库并思考......"):
        res_stream = st.session_state['rag'].chain.stream({'input' : prompt} , config_data.session_config)
        def capture(generator, cache_list):
            for chunk in generator:
                cache_list.append(chunk)
                yield chunk

        st.chat_message("assistant").write_stream(capture(res_stream , ai_res_list))
        # yield 返回迭代器  捕获迭代器中的信息


        st.session_state["message"].append({'role': 'assistant', 'context': "".join(ai_res_list)})

        # ["a","b","c"] "".join()   ->  ["abc"]