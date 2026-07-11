import streamlit as st
import re
from collections import defaultdict

# --------------------------------------------------------------------------
# 1. 채점 기준표 (Rubric) - 모든 로직의 핵심 데이터
# --------------------------------------------------------------------------
# 의미 기반 채점을 위해 동의어/유사 표현을 리스트로 묶음
# check_keywords 함수는 각 내부 리스트에서 하나 이상의 키워드가 존재하는지 체크
GRADING_RUBRIC = {
    "1": {
        "title": "[세트 1] 사회적 촉진과 억제",
        "q1": {
            "total_score": 3,
            "prompts": {
                "a": {"keywords": [['쉽', '익숙'], ['과제', '과업']], "answer": "비교적 쉬운 과제나 익숙한 과업", "score": 1},
                "b": {"keywords": [['새롭', '복잡'], ['수학 문제', '과제']], "answer": "새롭고 복잡한 수학 문제를 푸는 경우", "score": 1},
                "c": {"keywords": [['혼자'], ['집중']], "answer": "차분하게 혼자 집중하는 시간을 가지는 것", "score": 1},
            }
        },
        "q2": {
            "total_score": 4,
            "methods": ["대조", "예시"],
            "content_keywords": ["사회적 촉진", "사회적 억제"],
            "answer": "사회적 촉진이란 타인이 있을 때 익숙한 과업의 능력이 향상되는 것으로, 어려운 과제를 할 때 능력이 저하되는 사회적 억제와는 차이를 보입니다. (대조) 예를 들어, 간단한 암기 과제를 친구와 함께 공부할 때 효율이 오르는 경우가 이에 해당합니다. (예시)"
        },
        "q3": {
            "total_score": 6,
            "topic": "사회적 억제가 나타나는 장면",
            "effect_keywords": ["사회적 억제", "수행 능력 저하", "압박감", "긴장감", "불안"],
            "answer": {
                "visual_element": "많은 관중 앞에서 피아노 연주를 하다 실수하고 당황하는 모습",
                "visual_effect": "타인의 존재가 복잡한 과제 수행에 부정적 영향을 미치는 '사회적 억제' 현상을 시각적으로 전달함",
                "audio_element": "점점 빨라지고 불규칙해지는 심장 박동 소리",
                "audio_effect": "사회적 억제가 유발하는 내면의 압박감을 청각적으로 극대화함"
            }
        }
    },
    "2": {
        "title": "[세트 2] 정전기",
        "q1": {
            "total_score": 3,
            "prompts": {
                "a": {"keywords": [['마찰'], ['전자', '전기'], ['이동', '옮겨감']], "answer": "물체끼리의 마찰로 전자가 이동하면서 발생함", "score": 1},
                "b": {"keywords": [['물', '수분', '습도'], ['중성']], "answer": "물 분자가 전기들을 중성 상태로 만들기 때문", "score": 1},
                "c": {"keywords": [['금속', '전도체'], ['방전', '빠져나감']], "answer": "전기가 금속을 통해 먼저 빠져나가기 때문", "score": 1},
            }
        },
        "q2": {
            "total_score": 4,
            "methods": ["정의", "대조"],
            "content_keywords": ["정전기", "전류"],
            "answer": "정전기란 마찰로 생긴 전기가 흐르지 않고 한곳에 머물러 있는 현상입니다. (정의) 이는 전선을 따라 계속 흐르는 성질을 가진 전류와는 뚜렷이 구분됩니다. (대조)"
        },
        "q3": {
            "total_score": 6,
            "topic": "정전기 예방법 시연 장면",
            "effect_keywords": ["전도체", "방전", "중성", "중화", "수분", "습도"],
            "answer": {
                "visual_element": "자동차 문고리를 맨손으로 잡기 전, 열쇠 끝으로 문고리를 먼저 톡 치는 장면",
                "visual_effect": "몸에 쌓인 전기가 전도체인 금속(열쇠)을 통해 먼저 빠져나가는 예방 원리를 시각적으로 보여줌",
                "audio_element": "'파직!'하는 작은 스파크 효과음이 들리는 것",
                "audio_effect": "눈에 보이지 않는 전기가 방전되는 과학 현상을 소리로 표현하여 시청자의 이해를 도움"
            }
        }
    },
    "3": {
        "title": "[세트 3] AI와 예술",
        "q1": {
            "total_score": 3,
            "prompts": {
                "a": {"keywords": [['감상자', '보는 이'], ['감동', '미적 쾌감', '예술적 경험']], "answer": "감상자에게 감동이나 미적 쾌감을 주기 때문에", "score": 1},
                "b": {"keywords": [['의도', '고뇌', '과정'], ['없어', '부재']], "answer": "작가의 창작 의도나 고뇌의 과정이 없어서", "score": 1},
                "c": {"keywords": [['인간'], ['도구'], ['의도 실현']], "answer": "인간이 AI를 도구로 삼아 창작 의도를 실현할 때", "score": 1},
            }
        },
        "q2": {
            "total_score": 4,
            "methods": ["대조", "인과"],
            "content_keywords": ["결과", "과정", "의도"],
            "answer": "AI 그림을 예술로 보는 관점은 '결과'를 중시하는 반면, 반대 관점은 '과정'을 중시한다는 점에서 차이를 보입니다. (대조) 특히 반대 측은 창작 의도가 없기 때문에 진정한 예술이 될 수 없다고 주장합니다. (인과)"
        },
        "q3": {
            "total_score": 6,
            "topic": "필자의 견해 (인간과 AI의 협업)",
            "effect_keywords": ["창작 의도", "도구", "고뇌", "경험", "의도 실현", "예술가"],
            "answer": {
                "visual_element": "화가가 자신의 스케치를 AI에 입력 후, 생성된 여러 이미지를 직접 수정·조합하여 최종 작품을 완성하는 과정",
                "visual_effect": "AI가 인간의 '창작 의도'를 구현하는 '도구'로 사용될 수 있음을 시각적으로 증명함",
                "audio_element": "'이 부분은 이런 느낌으로...'와 같이, 작품을 만드는 내내 자신의 의도를 설명하는 화가의 목소리 (나레이션)",
                "audio_effect": "AI 기술 뒤에 숨겨진 '예술가 특유의 경험과 고뇌'를 직접 전달하여 작품의 예술적 가치를 뒷받침함"
            }
        }
    }
}

# 설명 방법별 특징 키워드
METHOD_CHARACTERISTICS = {
    "정의": ["란", "이다", "입니다", "말한다", "뜻한다", "의미한다"],
    "예시": ["예를 들어", "가령", "같은 것", "그 예이다"],
    "대조": ["달리", "와는 다르게", "반해", "반면", "차이"],
    "비교": ["비슷하다", "유사하다", "처럼", "같이", "공통점"],
    "인과": ["때문에", "로 인해", "결과", "따라서", "원인"],
    "분류": ["나뉜다", "나눌 수 있다", "종류", "묶을 수 있다", "구분"],
    "분석": ["구성된다", "이루어져 있다", "요소는"],
}


# --------------------------------------------------------------------------
# 2. 채점 로직 함수
# --------------------------------------------------------------------------

def check_keywords(text, keyword_groups):
    """텍스트에 필수 키워드 그룹이 모두 포함되었는지 확인"""
    if not text:
        return False
    for group in keyword_groups:
        if not any(keyword in text for keyword in group):
            return False
    return True

def grade_q1(set_num, answers):
    """서논술형 1 채점"""
    rubric = GRADING_RUBRIC[set_num]['q1']
    score = 0
    feedback = ""
    for key, user_answer in answers.items():
        prompt_rubric = rubric['prompts'][key]
        if check_keywords(user_answer, prompt_rubric['keywords']):
            score += prompt_rubric['score']
            feedback += f"  - **㉻{key} (1/1점):** 정답입니다.\n"
        else:
            missing_keywords = [f"'{'/'.join(group)}'" for group in prompt_rubric['keywords'] if not any(k in user_answer for k in group)]
            feedback += f"  - **㉻{key} (0/1점):** 오답입니다. 필수 키워드({', '.join(missing_keywords)})가 누락되거나 잘못된 개념이 사용되었습니다.\n"
            feedback += f"    - 모범 답안: {prompt_rubric['answer']}\n"
    return score, feedback

def grade_q2(set_num, answer):
    """서논술형 2 채점"""
    rubric = GRADING_RUBRIC[set_num]['q2']
    score = 0
    feedback = ""
    
    # 1. 설명 방법 2개 추출
    try:
        parts = re.findall(r'(.*?)$(.*?)$', answer, re.DOTALL)
        if len(parts) != 2:
            feedback += "  - **[감점] 형식 오류:** '(설명방법)' 형태가 2개 발견되지 않았습니다. (0/4점)\n"
            feedback += f"    - 모범 답안: {rubric['answer']}\n"
            return 0, feedback

        sentences = [parts[0][0].strip(), parts[1][0].strip()]
        methods = [parts[0][1].strip(), parts[1][1].strip()]
    except Exception:
        feedback += "  - **[감점] 형식 오류:** 답변에서 설명 방법과 문장을 추출하는 데 실패했습니다. (0/4점)\n"
        feedback += f"    - 모범 답안: {rubric['answer']}\n"
        return 0, feedback


    # 2. 채점 항목별 검사
    # 항목 1: 방법의 다양성
    if methods[0] != methods[1]:
        score += 1
        feedback += f"  - **(1/1점) 방법의 다양성:** 좋습니다. 서로 다른 2가지 방법(`{methods[0]}`, `{methods[1]}`)을 사용했습니다.\n"
    else:
        feedback += f"  - **(0/1점) 방법의 다양성:** 감점. `{methods[0]}` 방법을 중복 사용했습니다. 서로 다른 2가지 방법을 사용해야 합니다.\n"

    # 항목 2, 3: 명칭-서술 일치
    for i, method in enumerate(methods):
        is_match = False
        if method in METHOD_CHARACTERISTICS:
            if any(char_keyword in sentences[i] for char_keyword in METHOD_CHARACTERISTICS[method]):
                is_match = True
        
        if is_match:
            score += 1
            feedback += f"  - **(1/1점) 명칭-서술 일치 ({i+1}):** 좋습니다. `{method}` 방법의 특징이 문장에 잘 드러납니다.\n"
        else:
            feedback += f"  - **(0/1점) 명칭-서술 일치 ({i+1}):** 감점. 문장에 `{method}` 방법의 특징(예: {METHOD_CHARACTERISTICS.get(method, [])})이 나타나지 않습니다.\n"

    # 항목 4: 내용 및 형식 충실성
    is_content_ok = any(keyword in answer for keyword in rubric['content_keywords'])
    is_length_ok = 100 <= len(answer) <= 150

    if is_content_ok and is_length_ok:
        score += 1
        feedback += "  - **(1/1점) 내용 및 형식:** 좋습니다. 본문 핵심어 포함 및 분량 조건을 모두 충족했습니다.\n"
    else:
        if not is_content_ok:
            feedback += f"  - **(0/1점) 내용 및 형식:** 감점. 본문 핵심어(예: {rubric['content_keywords']})가 포함되지 않았습니다.\n"
        if not is_length_ok:
            feedback += f"  - **(0/1점) 내용 및 형식:** 감점. 글자 수 조건(100-150자)을 충족하지 못했습니다. (현재 {len(answer)}자)\n"

    if score < 4:
         feedback += f"\n    - 모범 답안: {rubric['answer']}\n"
            
    return score, feedback

def grade_q3(set_num, answers):
    """서논술형 3 채점"""
    rubric = GRADING_RUBRIC[set_num]['q3']
    total_score = 0
    feedback = ""

    parts = {
        "시각(Ⓐ)": {"element": "visual_element", "effect": "visual_effect", "user_element": answers['a_element'], "user_effect": answers['a_effect']},
        "청각(Ⓑ)": {"element": "audio_element", "effect": "audio_effect", "user_element": answers['b_element'], "user_effect": answers['b_effect']}
    }

    for part_name, part_data in parts.items():
        part_score = 0
        part_feedback = f"  - **{part_name} 부분 (최대 3점):**\n"
        
        # 1. 요소 서술 채점 (1점)
        # 이 부분은 창의성을 존중하므로, 내용이 비어있지만 않으면 1점 부여
        if part_data['user_element'].strip():
            part_score += 1
            part_feedback += "    - **(1/1점) 요소 서술:** 좋습니다. 구체적인 장면/소리를 제시했습니다.\n"
        else:
            part_feedback += "    - **(0/1점) 요소 서술:** 감점. 장면/소리 서술이 비어있습니다.\n"

        # 2. 효과 서술 채점 (최대 2점)
        effect_score = 0
        # 2-1. 내적 논리 (요소-효과 연결성) - 내용이 있으면 1점
        if part_data['user_effect'].strip():
            effect_score += 1
            # 2-2. 본문 근거 (효과-본문 연결성) - 핵심 키워드 있으면 +1점
            if any(keyword in part_data['user_effect'] for keyword in rubric['effect_keywords']):
                effect_score += 1
                part_feedback += f"    - **(2/2점) 효과 서술:** 훌륭합니다. 제시한 요소의 효과를 본문 핵심 개념(`{'/'.join(rubric['effect_keywords'])}`)에 근거하여 논리적으로 서술했습니다.\n"
            else:
                 part_feedback += f"    - **(1/2점) 효과 서술:** 아쉽습니다. 효과에 대한 서술은 있으나, 본문의 핵심 개념(`{'/'.join(rubric['effect_keywords'])}`)과의 연결성이 부족합니다. '재미있다', '흥미롭다'와 같은 일반적 서술은 감점 요인입니다.\n"
        else:
            part_feedback += "    - **(0/2점) 효과 서술:** 감점. 효과 서술이 비어있습니다.\n"

        part_score += effect_score
        total_score += part_score
        feedback += part_feedback
        if part_score < 3:
            feedback += f"      - 모범 답안 예시:\n"
            feedback += f"        - 요소: {rubric['answer'][part_data['element']]}\n"
            feedback += f"        - 효과: {rubric['answer'][part_data['effect']]}\n\n"
            
    return total_score, feedback


# --------------------------------------------------------------------------
# 3. Streamlit UI 구성
# --------------------------------------------------------------------------

st.set_page_config(layout="wide")

st.title("📚 서·논술형 문항 자동 채점 시스템")
st.markdown("앞서 정의한 채점 기준표를 바탕으로 학생 답안을 자동으로 채점하고, 구체적인 피드백을 제공합니다.")

# 세트 선택
set_choice = st.selectbox(
    "채점할 문제 세트를 선택하세요.",
    options=list(GRADING_RUBRIC.keys()),
    format_func=lambda x: GRADING_RUBRIC[x]['title']
)

st.header(f"{GRADING_RUBRIC[set_choice]['title']} 답안 입력")
st.divider()

# 문항별 답안 입력 필드
total_possible_score = 0
user_answers = {}

# --- 서·논술형 1 ---
q1_rubric = GRADING_RUBRIC[set_choice]['q1']
total_possible_score += q1_rubric['total_score']
st.subheader(f"[서·논술형 1] 표 요약하기 (총 {q1_rubric['total_score']}점)")
q1_answers = {}
cols_q1 = st.columns(3)
with cols_q1[0]:
    q1_answers['a'] = st.text_input("답안 ㉠")
with cols_q1[1]:
    q1_answers['b'] = st.text_input("답안 ㉡")
with cols_q1[2]:
    q1_answers['c'] = st.text_input("답안 ㉢")
user_answers['q1'] = q1_answers
st.divider()

# --- 서·논술형 2 ---
q2_rubric = GRADING_RUBRIC[set_choice]['q2']
total_possible_score += q2_rubric['total_score']
st.subheader(f"[서·논술형 2] 설명문 작성하기 (총 {q2_rubric['total_score']}점)")
user_answers['q2'] = st.text_area(
    f"조건: {', '.join(q2_rubric['methods'])} 방법을 사용하여 100-150자 내외의 한 문단으로 작성",
    height=150,
    placeholder="예시: ...입니다. (정의) ...와는 차이가 있습니다. (대조)"
)
st.divider()

# --- 서·논술형 3 ---
q3_rubric = GRADING_RUBRIC[set_choice]['q3']
total_possible_score += q3_rubric['total_score']
st.subheader(f"[서·논술형 3] 영상 기획안 작성하기 (총 {q3_rubric['total_score']}점)")
st.markdown(f"**주제:** {q3_rubric['topic']}")
q3_answers = {}
cols_q3 = st.columns(2)
with cols_q3[0]:
    q3_answers['a_element'] = st.text_area("시각 요소(Ⓐ) 서술")
    q3_answers['a_effect'] = st.text_area("시각 효과(Ⓐ) 서술")
with cols_q3[1]:
    q3_answers['b_element'] = st.text_area("청각 요소(Ⓑ) 서술")
    q3_answers['b_effect'] = st.text_area("청각 효과(Ⓑ) 서술")
user_answers['q3'] = q3_answers
st.divider()

# 채점 버튼 및 결과 표시
if st.button("🚀 채점 시작하기", type="primary", use_container_width=True):
    st.header("📊 채점 결과")
    
    total_score = 0

    # Q1 채점
    score, feedback = grade_q1(set_choice, user_answers['q1'])
    total_score += score
    st.subheader(f"[서·논술형 1] 채점 결과: {score} / {q1_rubric['total_score']}점")
    st.markdown(feedback)
    st.divider()
    
    # Q2 채점
    score, feedback = grade_q2(set_choice, user_answers['q2'])
    total_score += score
    st.subheader(f"[서·논술형 2] 채점 결과: {score} / {q2_rubric['total_score']}점")
    st.markdown(feedback)
    st.divider()

    # Q3 채점
    score, feedback = grade_q3(set_choice, user_answers['q3'])
    total_score += score
    st.subheader(f"[서·논술형 3] 채점 결과: {score} / {q3_rubric['total_score']}점")
    st.markdown(feedback)
    st.divider()
    
    # 최종 점수
    st.header(f"🎉 총점: {total_score} / {total_possible_score} 점")
