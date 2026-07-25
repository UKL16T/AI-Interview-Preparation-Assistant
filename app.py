import streamlit as st
from pypdf import PdfReader
from google import genai
from dotenv import load_dotenv
import os
import json
import re
import time
from datetime import datetime

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("⚠️ Gemini API key not found. Please add GEMINI_API_KEY to your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)

st.set_page_config(
    page_title="AI Interview Prep Assistant",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

MODEL_NAME = "gemini-3-flash-preview"


st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.block-container {
    padding-top: 1.5rem;
    padding-bottom: 3rem;
    max-width: 1100px;
}

/* ---------- Header ---------- */
.hero {
    text-align: center;
    padding: 28px 20px 22px 20px;
    border-radius: 20px;
    background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 45%, #ec4899 100%);
    margin-bottom: 28px;
    box-shadow: 0 10px 30px rgba(99,102,241,0.25);
}

.main-title {
    font-size: 38px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 6px;
    letter-spacing: -0.5px;
}

.subtitle {
    font-size: 16px;
    color: rgba(255,255,255,0.9);
    font-weight: 500;
}

/* ---------- Badges ---------- */
.badge-row {
    display: flex;
    gap: 10px;
    justify-content: center;
    flex-wrap: wrap;
    margin-top: 14px;
}

.badge {
    background: rgba(255,255,255,0.18);
    color: #fff;
    padding: 6px 14px;
    border-radius: 30px;
    font-size: 13px;
    font-weight: 600;
    border: 1px solid rgba(255,255,255,0.3);
}

/* ---------- Question Card ---------- */
.question-card {
    padding: 26px 28px;
    border-radius: 18px;
    background: linear-gradient(135deg, rgba(99,102,241,0.08), rgba(236,72,153,0.06));
    border: 1px solid rgba(139,92,246,0.25);
    margin-top: 10px;
    margin-bottom: 22px;
}

.question-tag {
    display: inline-block;
    font-size: 12px;
    font-weight: 700;
    color: #7c3aed;
    background: rgba(124,58,237,0.12);
    padding: 4px 12px;
    border-radius: 20px;
    margin-bottom: 10px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.question-number {
    font-size: 13px;
    font-weight: 600;
    color: #9061f9;
    opacity: 0.85;
}

.question-text {
    font-size: 22px;
    font-weight: 700;
    margin-top: 8px;
    line-height: 1.4;
}

/* ---------- Feedback Card ---------- */
.feedback-card {
    padding: 22px;
    border-radius: 16px;
    border: 1px solid rgba(150,150,150,0.2);
    margin-top: 12px;
    background: rgba(120,120,120,0.04);
}

.section-label {
    font-weight: 700;
    font-size: 15px;
    margin-top: 14px;
    margin-bottom: 6px;
}

/* ---------- Timer ---------- */
.timer-chip {
    display: inline-block;
    background: rgba(239,68,68,0.1);
    color: #ef4444;
    font-weight: 700;
    padding: 6px 16px;
    border-radius: 20px;
    font-size: 14px;
}

/* ---------- Misc ---------- */
hr {
    opacity: 0.15;
}

.small-muted {
    font-size: 13px;
    opacity: 0.65;
}

.stButton>button {
    border-radius: 10px;
    font-weight: 600;
}

</style>
""", unsafe_allow_html=True)


defaults = {
    "interview_started": False,
    "questions": [],
    "question_meta": [],       # list of {"type": "Technical"/"Behavioral"/"Situational"}
    "current_question": 0,
    "answers": [],
    "feedback": [],
    "resume_text": "",
    "interview_finished": False,
    "question_start_time": None,
    "show_feedback": False,
    "summary_report": None,
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


def extract_resume_text(uploaded_file):
    reader = PdfReader(uploaded_file)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


def clean_json_response(text):
    text = text.strip()
    text = re.sub(r"^```json", "", text)
    text = re.sub(r"^```", "", text)
    text = re.sub(r"```$", "", text)
    return text.strip()


def safe_generate_json(prompt, retries=2):
    """Call the model and parse JSON, retrying once on failure."""
    last_error = None
    for attempt in range(retries + 1):
        try:
            response = client.models.generate_content(
                model=MODEL_NAME,
                contents=prompt
            )
            cleaned = clean_json_response(response.text)
            return json.loads(cleaned)
        except Exception as e:
            last_error = e
            time.sleep(0.6)
    raise last_error


def format_time(seconds):
    seconds = int(seconds)
    m, s = divmod(seconds, 60)
    return f"{m:02d}:{s:02d}"


def generate_questions(resume_text, role, interview_type, difficulty, number_questions):

    prompt = f"""
You are an experienced interviewer conducting a realistic job interview.

CANDIDATE RESUME:
{resume_text}

TARGET JOB ROLE:
{role}

INTERVIEW TYPE:
{interview_type}

DIFFICULTY:
{difficulty}

Generate exactly {number_questions} personalized interview questions.

Rules:
1. Questions must be relevant to the target role.
2. Use candidate skills, projects, internships and experience from the resume.
3. Include practical / scenario-based questions where appropriate.
4. Avoid duplicate or overly generic questions.
5. Match the selected difficulty.
6. Do not provide answers.
7. For each question, classify it as one of: "Technical", "Behavioral", "Situational", "Resume-based".
8. Return ONLY a JSON array of objects with this exact structure, nothing else:

[
    {{"question": "Tell me about your Data Analysis project.", "type": "Resume-based"}},
    {{"question": "How have you used SQL in your projects?", "type": "Technical"}},
    {{"question": "Describe a time you handled conflicting priorities.", "type": "Behavioral"}}
]
"""

    data = safe_generate_json(prompt)
    return data


def evaluate_answer(question, answer, role, time_taken):

    prompt = f"""
You are evaluating a candidate in a professional job interview.

Target Role:
{role}

Interview Question:
{question}

Candidate Answer:
{answer}

Time taken by candidate to answer: {time_taken} seconds.

Evaluate the candidate fairly and constructively.

Give:
1. Score from 0 to 10
2. What was good about the answer
3. What can be improved
4. A better example answer
5. A one-word tag for confidence level shown: "High", "Medium", or "Low"

Return ONLY valid JSON using this exact structure, nothing else:

{{
    "score": 8,
    "strength": "The candidate explained the concept clearly.",
    "improvement": "The answer could include a practical example.",
    "better_answer": "A stronger answer would be...",
    "confidence": "Medium"
}}
"""

    return safe_generate_json(prompt)


def generate_summary_report(role, questions, answers, feedback):

    qa_blob = ""
    for i, (q, a, f) in enumerate(zip(questions, answers, feedback)):
        qa_blob += f"\nQ{i+1} ({f.get('confidence','-')} confidence, score {f['score']}/10): {q}\nAnswer: {a}\n"

    prompt = f"""
You are a senior hiring manager reviewing a completed mock interview for the role of {role}.

Below are all questions, candidate answers and per-question scores:
{qa_blob}

Write a concise overall performance summary. Return ONLY valid JSON with this structure:

{{
    "overall_summary": "2-3 sentence overview of performance",
    "top_strengths": ["strength 1", "strength 2", "strength 3"],
    "key_improvement_areas": ["area 1", "area 2", "area 3"],
    "hiring_recommendation": "one of: Strong Hire / Hire / Borderline / Needs More Practice",
    "next_steps": ["actionable tip 1", "actionable tip 2", "actionable tip 3"]
}}
"""

    return safe_generate_json(prompt)


def build_transcript_text(role, interview_type, difficulty, questions, answers, feedback, summary):

    lines = []
    lines.append("AI INTERVIEW PREPARATION ASSISTANT — SESSION REPORT")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append(f"Role: {role} | Type: {interview_type} | Difficulty: {difficulty}")
    lines.append("=" * 60)

    scores = [float(f["score"]) for f in feedback]
    avg = sum(scores) / len(scores) if scores else 0
    lines.append(f"\nOverall Score: {avg:.1f}/10\n")

    if summary:
        lines.append("SUMMARY")
        lines.append("-" * 40)
        lines.append(summary.get("overall_summary", ""))
        lines.append("\nTop Strengths:")
        for s in summary.get("top_strengths", []):
            lines.append(f"  • {s}")
        lines.append("\nKey Improvement Areas:")
        for s in summary.get("key_improvement_areas", []):
            lines.append(f"  • {s}")
        lines.append(f"\nHiring Recommendation: {summary.get('hiring_recommendation', '-')}")
        lines.append("\nNext Steps:")
        for s in summary.get("next_steps", []):
            lines.append(f"  • {s}")
        lines.append("")

    lines.append("QUESTION-WISE DETAIL")
    lines.append("-" * 40)
    for i, (q, a, f) in enumerate(zip(questions, answers, feedback)):
        lines.append(f"\nQ{i+1}: {q}")
        lines.append(f"Your Answer: {a}")
        lines.append(f"Score: {f['score']}/10")
        lines.append(f"Strength: {f['strength']}")
        lines.append(f"Improvement: {f['improvement']}")
        lines.append(f"Suggested Better Answer: {f['better_answer']}")

    return "\n".join(lines)

def reset_interview():
    st.session_state.interview_started = False
    st.session_state.questions = []
    st.session_state.question_meta = []
    st.session_state.current_question = 0
    st.session_state.answers = []
    st.session_state.feedback = []
    st.session_state.resume_text = ""
    st.session_state.interview_finished = False
    st.session_state.question_start_time = None
    st.session_state.show_feedback = False
    st.session_state.summary_report = None


st.markdown(
    f"""
    <div class="hero">
        <div class="main-title">🎯 AI Interview Preparation Assistant</div>
        <div class="subtitle">Practice smarter. Get personalized questions and instant AI feedback.</div>
    </div>
    """,
    unsafe_allow_html=True
)


with st.sidebar:

    st.header("⚙️ Interview Setup")

    job_role = st.selectbox(
        "🎯 Target Job Role",
        [
            "Data Analyst",
            "Software Developer",
            "Data Scientist",
            "AI/ML Engineer",
            "Business Analyst",
            "Web Developer",
            "Python Developer"
        ]
    )

    interview_type = st.selectbox(
        "🗂️ Interview Type",
        ["Mixed", "Technical", "HR"]
    )

    difficulty = st.select_slider(
        "🔥 Difficulty",
        options=["Easy", "Medium", "Hard"],
        value="Medium"
    )

    number_questions = st.selectbox(
        "🔢 Number of Questions",
        [5, 7, 10]
    )

    # NEW FEATURE: optional per-question timer
    enable_timer = st.toggle("⏱️ Enable answer timer", value=True)
    if enable_timer:
        time_limit_min = st.slider("Suggested time per question (min)", 1, 5, 2)
    else:
        time_limit_min = None

    st.divider()

    if st.session_state.interview_started:
        st.success("🟢 Interview Active")
        if st.button("🔄 Start New Interview", use_container_width=True):
            reset_interview()
            st.rerun()
    else:
        st.caption("Fill your preferences above, then upload your resume to begin.")




if not st.session_state.interview_started:

    st.subheader("👋 Ready for your mock interview?")
    st.write(
        "Upload your resume and the AI interviewer will create "
        "personalized questions based on your skills and target role."
    )

    st.divider()

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("🤖 Interview Mode", interview_type)
    with col2:
        st.metric("🎯 Target Role", job_role)
    with col3:
        st.metric("🔥 Difficulty", difficulty)

    st.divider()

    st.subheader("📄 Step 1 — Upload Resume")

    uploaded_file = st.file_uploader("Upload your resume (PDF)", type=["pdf"])

    if uploaded_file:
        try:
            resume_text = extract_resume_text(uploaded_file)

            if not resume_text.strip():
                st.error("Unable to extract text from this PDF. Try a text-based (not scanned) PDF.")
            else:
                st.success("✅ Resume uploaded and processed successfully!")

                with st.expander("👀 Preview extracted resume"):
                    st.text(resume_text[:5000])

                st.subheader("🚀 Step 2 — Start Your Interview")

                st.info(
                    f"""
                    **Role:** {job_role}
                    **Interview:** {interview_type}
                    **Difficulty:** {difficulty}
                    **Questions:** {number_questions}
                    **Timer:** {"On — " + str(time_limit_min) + " min/question" if enable_timer else "Off"}
                    """
                )

                if st.button("🎤 Start AI Interview", type="primary", use_container_width=True):
                    with st.spinner("🤖 AI interviewer is analysing your resume..."):
                        try:
                            raw_questions = generate_questions(
                                resume_text, job_role, interview_type, difficulty, number_questions
                            )

                            questions = [q["question"] for q in raw_questions]
                            meta = [{"type": q.get("type", "General")} for q in raw_questions]

                            st.session_state.resume_text = resume_text
                            st.session_state.questions = questions
                            st.session_state.question_meta = meta
                            st.session_state.current_question = 0
                            st.session_state.answers = []
                            st.session_state.feedback = []
                            st.session_state.interview_started = True
                            st.session_state.question_start_time = time.time()

                            st.rerun()

                        except Exception as e:
                            st.error(f"Unable to generate interview: {e}")

        except Exception as e:
            st.error(f"Resume processing error: {e}")



elif not st.session_state.interview_finished:

    questions = st.session_state.questions
    index = st.session_state.current_question
    total_questions = len(questions)

    if st.session_state.question_start_time is None:
        st.session_state.question_start_time = time.time()

    # -----------------------------------------
    # Progress
    # -----------------------------------------

    progress = index / total_questions
    st.progress(progress, text=f"Question {index + 1} of {total_questions}")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Question", f"{index + 1}/{total_questions}")

    with col2:
        st.metric("Completed", index)

    with col3:
        if st.session_state.feedback:
            average = sum(item["score"] for item in st.session_state.feedback) / len(st.session_state.feedback)
            st.metric("Current Score", f"{average:.1f}/10")
        else:
            st.metric("Current Score", "--")


    current_question = questions[index]
    q_type = st.session_state.question_meta[index]["type"] if index < len(st.session_state.question_meta) else "General"

    st.markdown(
        f"""
        <div class="question-card">
        <div class="question-tag">{q_type}</div><br/>
        <div class="question-number">INTERVIEW QUESTION {index + 1}</div>
        <div class="question-text">{current_question}</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    if enable_timer and not st.session_state.show_feedback:
        elapsed = time.time() - st.session_state.question_start_time
        limit_sec = time_limit_min * 60
        remaining = max(0, limit_sec - elapsed)
        st.markdown(
            f'<span class="timer-chip">⏱️ Suggested time remaining: {format_time(remaining)}</span>',
            unsafe_allow_html=True
        )
        st.caption("This is just a guide — you can still submit anytime.")


    answer = st.text_area(
        "💬 Your Answer",
        height=180,
        placeholder=(
            "Type your interview answer here. "
            "Try to answer as if you were speaking to a real interviewer..."
        ),
        key=f"answer_{index}"
    )

    word_count = len(answer.strip().split()) if answer.strip() else 0
    st.caption(f"💡 Tip: Give a clear answer with examples wherever possible.  •  Words: {word_count}")

   
    col_submit, col_skip = st.columns([3, 1])

    with col_submit:
        submit_clicked = st.button("Submit Answer →", type="primary", use_container_width=True)

    with col_skip:
        skip_clicked = st.button("Skip ⏭️", use_container_width=True)

    if submit_clicked:
        if len(answer.strip()) < 10:
            st.warning("Please provide a slightly more detailed answer.")
        else:
            time_taken = int(time.time() - st.session_state.question_start_time)
            with st.spinner("🤖 AI interviewer is evaluating your response..."):
                try:
                    evaluation = evaluate_answer(current_question, answer, job_role, time_taken)
                    st.session_state.answers.append(answer)
                    st.session_state.feedback.append(evaluation)
                    st.session_state.show_feedback = True
                    st.rerun()
                except Exception as e:
                    st.error(f"Evaluation failed: {e}")

    if skip_clicked:
        st.session_state.answers.append("(Skipped)")
        st.session_state.feedback.append({
            "score": 0,
            "strength": "N/A — question was skipped.",
            "improvement": "Try to attempt every question, even a partial answer helps.",
            "better_answer": "N/A",
            "confidence": "Low"
        })
        st.session_state.show_feedback = True
        st.rerun()

    # SHOW FEEDBACK
  
    if st.session_state.show_feedback and len(st.session_state.feedback) > index:

        result = st.session_state.feedback[index]
        score = result["score"]

        st.divider()
        st.subheader("🤖 AI Interviewer Feedback")

        col1, col2 = st.columns([1, 3])

        with col1:
            st.metric("Answer Score", f"{score}/10")
            st.progress(min(float(score) / 10, 1.0))
            if result.get("confidence"):
                st.caption(f"Confidence detected: **{result['confidence']}**")

        with col2:
            if score >= 8:
                st.success("🌟 Excellent response!")
            elif score >= 6:
                st.info("👍 Good response, but there is room for improvement.")
            else:
                st.warning("📚 This answer needs some improvement.")

        st.markdown('<div class="section-label">✅ What you did well</div>', unsafe_allow_html=True)
        st.write(result["strength"])

        st.markdown('<div class="section-label">🔧 What you can improve</div>', unsafe_allow_html=True)
        st.write(result["improvement"])

        with st.expander("💡 See a better example answer"):
            st.write(result["better_answer"])

       
  

        if index < total_questions - 1:
            if st.button("Next Question ➜", use_container_width=True):
                st.session_state.current_question += 1
                st.session_state.show_feedback = False
                st.session_state.question_start_time = time.time()
                st.rerun()
        else:
            if st.button("🏁 Finish Interview", type="primary", use_container_width=True):
                st.session_state.interview_finished = True
                st.session_state.show_feedback = False
                st.rerun()



else:

    st.balloons()
    st.title("🏆 Interview Performance Report")

    feedback = st.session_state.feedback
    scores = [float(item["score"]) for item in feedback]
    average_score = sum(scores) / len(scores) if scores else 0
    percentage = average_score * 10

    st.subheader("Your Results")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Overall Score", f"{average_score:.1f}/10")

    with col2:
        st.metric("Percentage", f"{percentage:.0f}%")

    with col3:
        if average_score >= 8:
            performance = "Excellent 🌟"
        elif average_score >= 6:
            performance = "Good 👍"
        else:
            performance = "Needs Practice 📚"
        st.metric("Performance", performance)

    st.progress(min(percentage / 100, 1.0))

    st.divider()

    st.subheader("🧠 AI Overall Summary")

    if st.session_state.summary_report is None:
        with st.spinner("🤖 Generating your overall performance summary..."):
            try:
                st.session_state.summary_report = generate_summary_report(
                    job_role, st.session_state.questions, st.session_state.answers, feedback
                )
            except Exception as e:
                st.session_state.summary_report = {}
                st.error(f"Could not generate summary: {e}")

    summary = st.session_state.summary_report

    if summary:
        st.markdown(f'<div class="feedback-card">{summary.get("overall_summary", "")}</div>', unsafe_allow_html=True)

        col_s, col_i = st.columns(2)
        with col_s:
            st.markdown("**💪 Top Strengths**")
            for s in summary.get("top_strengths", []):
                st.write(f"• {s}")
        with col_i:
            st.markdown("**🎯 Areas to Improve**")
            for s in summary.get("key_improvement_areas", []):
                st.write(f"• {s}")

        st.markdown(f"**Hiring Recommendation:** {summary.get('hiring_recommendation', '-')}")

        st.markdown("**📌 Recommended Next Steps**")
        for s in summary.get("next_steps", []):
            st.write(f"• {s}")

    st.divider()

    st.subheader("📊 Question-wise Analysis")

    for i, (question, answer, result) in enumerate(
        zip(st.session_state.questions, st.session_state.answers, feedback)
    ):
        q_type = st.session_state.question_meta[i]["type"] if i < len(st.session_state.question_meta) else "General"
        with st.expander(f"Question {i + 1} [{q_type}] — Score {result['score']}/10"):
            st.markdown("**Question**")
            st.write(question)
            st.markdown("**Your Answer**")
            st.write(answer)
            st.markdown("**AI Feedback**")
            st.write(result["improvement"])
            st.markdown("**Suggested Better Answer**")
            st.write(result["better_answer"])

    st.divider()

    if average_score >= 8:
        st.success("🌟 Excellent performance! You demonstrated strong interview readiness.")
    elif average_score >= 6:
        st.info("👍 Good performance. Review the AI feedback and practice your weaker answers.")
    else:
        st.warning("📚 More practice is recommended. Focus on detailed answers and practical examples.")

    transcript_text = build_transcript_text(
        job_role, interview_type, difficulty,
        st.session_state.questions, st.session_state.answers, feedback,
        summary
    )

    col_a, col_b = st.columns(2)

    with col_a:
        st.download_button(
            "⬇️ Download Full Report (.txt)",
            data=transcript_text,
            file_name=f"interview_report_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain",
            use_container_width=True
        )

    with col_b:
        if st.button("🔄 Practice Another Interview", type="primary", use_container_width=True):
            reset_interview()
            st.rerun()

st.divider()
st.caption("AI Interview Preparation Assistant • Powered by Generative AI")