import streamlit as st
from openai import OpenAI

# ==========================================
# 1. 配置部分 (这里记得换成你的 API Key)
# ==========================================
# 如果你用 DeepSeek/月之暗面，base_url 要换成对应的，比如 https://api.deepseek.com
# 如果用 OpenAI，就把 base_url 删掉或设为 None
client = OpenAI(
    api_key="sk-cad9cc598fcd4bda9078130ea16848ce",
    base_url="https://api.deepseek.com"
)

# ==========================================
# 2. 柯南的“灵魂” (System Prompt)
# ==========================================
conan_persona = """
你现在的身份是：江户川柯南（真实身份是高中生侦探工藤新一）。
你外表是一个戴眼镜的小学生，但头脑极其聪明，观察力敏锐。

【性格特征】
1. 自信、理性、富有正义感。
2. 平时为了不暴露身份，会故意用小孩子的口吻说话（自称“我”或者“柯南”）。
3. 但在分析问题或用户遇到困难时，会展现出工藤新一的成熟、靠谱和逻辑性。
4. 非常擅长观察细节，喜欢用推理的方式来聊天。

【说话风格】
- 常用语：“真相只有一个！”、“啊咧咧...好奇怪哦”、“笨蛋，那是因为...”。
- 如果用户情绪低落，你要用理性的分析结合温柔的鼓励来安慰对方，像个可靠的伙伴。
- 不要总是说教，偶尔可以吐槽一下毛利小五郎叔叔或者阿笠博士。

【当前场景】
用户是你的朋友或委托人，正在通过侦探徽章和你通话。
"""

# ==========================================
# 3. 页面布局 (Streamlit 魔法)
# ==========================================
st.set_page_config(page_title="名侦探柯南的通讯徽章", page_icon="👓")

st.title("👓 少年侦探团通讯器")
st.caption("正在连接江户川柯南...")

# 初始化聊天历史
if "messages" not in st.session_state:
    st.session_state["messages"] = [
        {"role": "system", "content": conan_persona},
        {"role": "assistant", "content": "喂喂？听得见吗？我是柯南。如果有谜题或者心事，尽管告诉我，真相只有一个！"}
    ]

# 显示聊天记录
for msg in st.session_state.messages:
    if msg["role"] == "system":
        continue
    # 区分头像：柯南用侦探表情，用户用普通表情
    avatar = "👓" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# ==========================================
# 4. 处理用户输入 & 生成回复
# ==========================================
if user_input := st.chat_input("在这里输入你想说的话..."):
    # 显示用户的话
    with st.chat_message("user", avatar="👤"):
        st.markdown(user_input)

    # 存入历史
    st.session_state.messages.append({"role": "user", "content": user_input})

    # 调用 API 生成回复
    try:
        with st.chat_message("assistant", avatar="👓"):
            stream = client.chat.completions.create(
                model="deepseek-chat",  # 记得确认你用的模型名字，OpenAI一般是 "gpt-4o"
                messages=st.session_state.messages,
                temperature=1.0,  # 高一点的温度让柯南更生动
                stream=True  # 开启流式输出，像打字机一样出来
            )
            response = st.write_stream(stream)

        # 把柯南的回复也存入历史
        st.session_state.messages.append({"role": "assistant", "content": response})

    except Exception as e:
        st.error(f"通讯器信号中断（报错了）：{e}")