
import streamlit as st
from google import genai
from google.genai import types
import time

# ==========================================
# 1. 페이지 설정
# ==========================================

st.set_page_config(
    page_title="AI 소감문 작성 도우미",
    page_icon="✍️",
    layout="centered"
)

st.title("✍️ AI 소감문 작성 도우미")

st.markdown("""
교육에서 얻은 배움과 느낀 점을 바탕으로
나만의 진정성 있는 소감문을 작성해 보세요.
""")

st.divider()


# ==========================================
# 2. 소감문 작성 단어 30개
# ==========================================

WORD_LIST = [
    "벅차오르다",
    "뿌듯하다",
    "감명 깊다",
    "경이롭다",
    "인상적이다",
    "설레다",
    "아쉽다",
    "뭉클하다",
    "신선하다",
    "생생하다",
    "깨달음",
    "성찰",
    "통찰력",
    "시야",
    "전환점",
    "밑거름",
    "자양분",
    "원동력",
    "한 뼘",
    "값지다",
    "발판",
    "도약",
    "정진하다",
    "실천",
    "유념하다",
    "초심",
    "끈기",
    "지평",
    "마중물",
    "이정표"
]


# ==========================================
# 3. Gemini 설정
# ==========================================

MODEL_NAME = "gemini-3.8-flash"

MAX_RETRIES = 4

RETRY_DELAYS = [2, 4, 8]


def get_gemini_client():

    try:
        api_key = st.secrets["gemini_api"]

        if not api_key:
            st.error("Gemini API 키가 비어 있습니다.")
            return None

        return genai.Client(api_key=api_key)

    except KeyError:

        st.error(
            "Gemini API 키를 찾을 수 없습니다.\n\n"
            "Streamlit Cloud의 Settings → Secrets에서 "
            "gemini_api를 등록해 주세요."
        )

        return None

    except Exception as e:

        st.error(f"API 연결 오류: {e}")

        return None


# ==========================================
# 4. 글자 수 계산
# ==========================================

def count_characters(text):
    return len(text)


# ==========================================
# 5. 일시적 오류인지 확인
# ==========================================

def is_temporary_error(error):

    error_text = str(error).upper()

    temporary_codes = [
        "503",
        "UNAVAILABLE",
        "429",
        "RESOURCE_EXHAUSTED",
        "500",
        "INTERNAL",
        "502",
        "504",
        "TIMEOUT"
    ]

    return any(
        code in error_text
        for code in temporary_codes
    )


# ==========================================
# 6. Gemini 소감문 생성
#    자동 재시도 기능 포함
# ==========================================

def generate_reflection(
    education,
    target_length,
    selected_words,
    personal_opinion,
    previous_draft=""
):

    client = get_gemini_client()

    if client is None:
        return None

    words_text = ", ".join(selected_words)

    prompt = f"""
당신은 학생들의 교육 소감문 작성을 도와주는
전문적인 글쓰기 도우미입니다.

다음 조건을 모두 지켜 소감문을 작성하세요.

[교육 주제]
{education}

[작성 조건]

1. 목표 글자 수는 공백 포함 약 {target_length}자입니다.
2. 자연스럽고 진정성 있는 학생 문체를 사용하세요.
3. 지나치게 인공지능 같은 표현은 피하세요.
4. 학생이 직접 교육에 참여하고 느낀 것처럼 작성하세요.
5. 다음 네 가지 내용을 반드시 포함하세요.

① 교육 내용 요약
② 교육을 통해 느낀 점
③ 새롭게 배우고 깨달은 점
④ 앞으로의 실천 계획

[반드시 활용해야 하는 단어]

{words_text}

[단어 활용 규칙]

- 선택된 단어를 모두 활용하세요.
- 단어를 단순히 나열하지 마세요.
- 문맥에 맞게 자연스럽게 사용하세요.
- 단어의 의미를 임의로 바꾸지 마세요.
- 필요한 경우 자연스러운 조사와 어미를 붙여 활용하세요.

[사용자가 입력한 간단한 소감]

{personal_opinion if personal_opinion.strip() else "별도로 입력한 소감 없음"}

[이전 소감문]

{previous_draft if previous_draft.strip() else "이전 소감문 없음"}

[작성 지침]

- 기존 소감문이 있다면 핵심 내용과 생각을 유지하면서 개선하세요.
- 교육 내용과 무관한 사실이나 경험을 지어내지 마세요.
- 사용자가 제공하지 않은 교육 활동을 임의로 만들지 마세요.
- 문단을 적절하게 나누세요.
- 제목은 작성하지 마세요.
- 소감문 본문만 출력하세요.
- 목표 글자 수에 최대한 가깝게 작성하세요.
- 선택된 단어가 모두 포함되었는지 확인하세요.
- 마지막 문단에는 앞으로의 실천 의지를 담으세요.
"""

    try:

        response = None

        for attempt in range(MAX_RETRIES):

            try:

                with st.spinner(
                    f"🤖 Gemini AI가 소감문을 작성하고 있습니다... "
                    f"({attempt + 1}/{MAX_RETRIES})"
                ):

                    response = client.models.generate_content(
                        model=MODEL_NAME,
                        contents=prompt,
                        config=types.GenerateContentConfig(
                            temperature=0.7,
                            max_output_tokens=4096
                        )
                    )

                if response and response.text:

                    return response.text.strip()

                raise Exception(
                    "Gemini에서 빈 응답을 반환했습니다."
                )

            except Exception as e:

                # 일시적인 서버 오류 확인

                if is_temporary_error(e):

                    if attempt < MAX_RETRIES - 1:

                        wait_time = RETRY_DELAYS[attempt]

                        st.warning(
                            f"Gemini 서버가 일시적으로 혼잡합니다. "
                            f"{wait_time}초 후 자동으로 다시 시도합니다. "
                            f"({attempt + 1}/{MAX_RETRIES - 1})"
                        )

                        time.sleep(wait_time)

                        continue

                    else:

                        st.error(
                            "Gemini 서버가 계속 혼잡하여 "
                            "소감문 생성에 실패했습니다.\n\n"
                            "잠시 후 다시 시도해 주세요."
                        )

                        return None

                else:

                    st.error(
                        f"Gemini API 오류가 발생했습니다: {e}"
                    )

                    return None

        return None

    finally:

        client.close()


# ==========================================
# 7. 세션 상태 초기화
# ==========================================

if "generated" not in st.session_state:
    st.session_state.generated = False

if "draft_editor" not in st.session_state:
    st.session_state.draft_editor = ""


# ==========================================
# 8. 교육 정보 입력
# ==========================================

st.subheader("📌 1. 교육 정보 입력")

education = st.text_input(
    "어떤 교육에 대한 소감문인가요?",
    placeholder="예: 디지털 리터러시 교육, 인성 교육, 진로 교육"
)

target_length = st.number_input(
    "원하는 소감문 글자 수",
    min_value=100,
    max_value=3000,
    value=500,
    step=50
)

st.caption("글자 수는 공백을 포함하여 계산합니다.")

st.divider()


# ==========================================
# 9. 단어 선택
# ==========================================

st.subheader("💡 2. 소감문에 활용할 단어 선택")

st.info(
    "아래 30개 단어 중 최소 5개, 최대 20개를 선택해 주세요."
)

selected_words = st.multiselect(
    "소감문에 넣고 싶은 단어를 선택하세요.",
    options=WORD_LIST,
    max_selections=20,
    placeholder="단어를 검색하거나 선택하세요."
)

word_count = len(selected_words)

col1, col2 = st.columns(2)

with col1:
    st.metric("선택한 단어", f"{word_count}개")

with col2:
    st.metric("선택 가능 단어", "5~20개")

if word_count < 5:

    st.warning(
        f"단어를 {5 - word_count}개 더 선택해 주세요."
    )

else:

    st.success("단어 선택이 완료되었습니다!")


st.divider()


# ==========================================
# 10. 간단한 소감 입력
# ==========================================

st.subheader("📝 3. 나의 간단한 소감 입력")

st.caption(
    "선택사항입니다. 교육에서 기억에 남는 내용이나 "
    "느낀 점을 자유롭게 작성해 주세요."
)

personal_opinion = st.text_area(
    "간단한 소감",
    placeholder=(
        "예: 이번 교육에서 가장 기억에 남았던 것은 ... "
        "앞으로는 ... 해보고 싶다."
    ),
    height=120
)


st.divider()


# ==========================================
# 11. 소감문 생성 버튼
# ==========================================

st.subheader("✨ 4. AI 소감문 작성")

generate_button = st.button(
    "✍️ 소감문 생성하기 / 다시 작성하기",
    type="primary",
    use_container_width=True
)


if generate_button:

    if not education.strip():

        st.warning("교육 주제를 입력해 주세요.")

    elif word_count < 5:

        st.warning(
            "소감문에 활용할 단어를 최소 5개 선택해 주세요."
        )

    elif word_count > 20:

        st.warning(
            "단어는 최대 20개까지 선택할 수 있습니다."
        )

    else:

        previous_draft = ""

        if st.session_state.generated:

            previous_draft = st.session_state.draft_editor

        result = generate_reflection(
            education=education,
            target_length=int(target_length),
            selected_words=selected_words,
            personal_opinion=personal_opinion,
            previous_draft=previous_draft
        )

        if result:

            st.session_state.draft_editor = result

            st.session_state.generated = True

            st.rerun()


# ==========================================
# 12. 생성된 소감문 수정 및 확인
# ==========================================

if st.session_state.generated:

    st.divider()

    st.subheader("📖 5. 생성된 소감문")

    st.success(
        "소감문이 생성되었습니다! "
        "아래 입력창에서 자유롭게 수정할 수 있습니다."
    )

    edited_text = st.text_area(
        "소감문 수정하기",
        key="draft_editor",
        height=350
    )

    current_length = count_characters(edited_text)

    col1, col2 = st.columns(2)

    with col1:

        st.metric(
            "현재 글자 수",
            f"{current_length}자"
        )

    with col2:

        st.metric(
            "목표 글자 수",
            f"{int(target_length)}자"
        )

    difference = current_length - int(target_length)

    if difference == 0:

        st.success("목표 글자 수와 정확히 일치합니다!")

    elif difference > 0:

        st.caption(
            f"목표보다 {difference}자 많습니다."
        )

    else:

        st.caption(
            f"목표보다 {abs(difference)}자 적습니다."
        )

    # 선택 단어 포함 여부 검사

    missing_words = [
        word
        for word in selected_words
        if word not in edited_text
        and not (
            word.endswith("다")
            and word[:-1] in edited_text
        )
    ]

    if missing_words:

        st.warning(
            "현재 소감문에 포함되지 않은 선택 단어: "
            + ", ".join(missing_words)
        )

    else:

        st.success(
            "선택한 단어가 모두 포함되어 있습니다!"
        )

    # TXT 파일 다운로드

    st.download_button(
        label="📥 소감문 TXT 파일 다운로드",
        data=edited_text,
        file_name="교육_소감문.txt",
        mime="text/plain",
        use_container_width=True
    )

    st.caption(
        "소감문을 수정한 후 다시 작성하기를 누르면 "
        "현재 내용을 참고하여 새로운 소감문을 생성합니다."
    )

    # 새 소감문 작성

    if st.button(
        "🔄 처음부터 새로 작성하기",
        use_container_width=True
    ):

        st.session_state.generated = False

        st.session_state.draft_editor = ""

        st.rerun()


# ==========================================
# 13. 하단 안내
# ==========================================

st.divider()

st.caption(
    "✍️ AI 소감문 작성 도우미 | Powered by Gemini 3.8 Flash"
)

st.caption(
    "AI가 작성한 소감문은 본인의 실제 경험과 생각에 맞게 "
    "확인하고 수정하여 사용해 주세요."
)
