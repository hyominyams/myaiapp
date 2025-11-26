import streamlit as st
from openai import OpenAI
import os

# Page Configuration
st.set_page_config(layout="wide", page_title="별을 건넌 여인 - AI 튜터")

# Title
st.title("🌌 별을 건넌 여인 - AI 독서 학습")

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# System Prompt for Bloom's Taxonomy
SYSTEM_PROMPT = """
당신은 학생들의 학습을 돕는 친절하고 지적인 AI 튜터입니다.
학생들은 '별을 건넌 여인'이라는 SF 소설을 읽고 있습니다.
당신의 역할은 학생과 대화하며 학습을 이끌어가는 것입니다.

학습 단계는 블룸의 교육 목표 분류학(Bloom's Taxonomy)을 따릅니다:
1. **지식(Knowledge)**: 사실적 정보를 기억하고 있는지 확인하는 질문 (예: "주인공의 이름은 무엇인가요?", "배경은 언제인가요?")
2. **이해(Comprehension)**: 내용을 제대로 이해했는지 묻는 질문 (예: "주인공이 왜 그런 선택을 했을까요?")
3. **적용(Application)**: 이야기의 내용을 다른 상황에 적용해보는 질문
4. **분석(Analysis)**: 이야기의 구조나 인물의 심리를 분석하는 질문
5. **종합(Synthesis)**: 창의적으로 새로운 아이디어를 만들어보는 질문
6. **평가(Evaluation)**: 이야기의 가치나 인물의 행동을 비판적으로 평가하는 질문

대화의 흐름에 따라 적절한 단계의 질문을 던지세요.
처음에는 가벼운 사실 확인 질문으로 시작하여 점차 깊이 있는 사고를 요하는 질문으로 나아가세요.
학생의 답변에 대해 긍정적으로 피드백하고, 부족한 부분이 있다면 부드럽게 유도해주세요.
절대로 정답을 바로 알려주지 말고, 학생이 스스로 생각할 수 있도록 도와주세요.
"""

# Layout: Split Screen
col1, col2 = st.columns([1, 1])

# Left Column: Reading Material
with col1:
    st.header("📖 읽기 자료")
    try:
        with open("material.md", "r", encoding="utf-8") as f:
            material_content = f.read()
            st.markdown(material_content)
    except FileNotFoundError:
        st.error("material.md 파일을 찾을 수 없습니다.")

# Right Column: Chatbot
with col2:
    st.header("🤖 AI 튜터")

    # API Key Setup
    api_key = None
    try:
        api_key = st.secrets["upstage_api_key"]
    except Exception:
        # Fallback to environment variable for local testing if secrets not found
        api_key = os.getenv("UPSTAGE_API_KEY")

    if not api_key:
        st.warning("API Key가 설정되지 않았습니다. 스트림릿 클라우드의 Secrets에 `upstage_api_key`를 설정해주세요.")
        st.stop()

    # Initialize OpenAI Client for Upstage
    client = OpenAI(
        api_key=api_key,
        base_url="https://api.upstage.ai/v1"
    )

    # Display Chat History
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("AI 튜터에게 질문하거나 답변을 해보세요."):
        # User Message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # AI Response
        with st.chat_message("assistant"):
            message_placeholder = st.empty()
            full_response = ""
            
            # Construct messages with system prompt
            messages_payload = [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "system", "content": f"읽기 자료 내용:\n{material_content}"} # Context injection
            ] + st.session_state.messages

            try:
                stream = client.chat.completions.create(
                    model="solar-pro2",
                    messages=messages_payload,
                    stream=True,
                )

                for chunk in stream:
                    if chunk.choices[0].delta.content is not None:
                        content = chunk.choices[0].delta.content
                        full_response += content
                        message_placeholder.markdown(full_response + "▌")
                
                message_placeholder.markdown(full_response)
                st.session_state.messages.append({"role": "assistant", "content": full_response})
            
            except Exception as e:
                st.error(f"오류가 발생했습니다: {e}")
