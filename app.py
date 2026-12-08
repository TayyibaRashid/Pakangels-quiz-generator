import json
import os
import streamlit as st
from groq import Groq

# Page configuration
st.set_page_config(page_title="AI Quiz Generator", page_icon="🧠", layout="centered")

st.title("🧠 AI Quiz Generator")
st.caption("Powered by Groq & OpenAI GPT-OSS 120B (Free Tier)")

# Sidebar for API Key & Quiz Settings
with st.sidebar:
    st.header("⚙️ Settings")
    api_key = st.text_input(
        "Groq API Key",
        type="password",
        value=os.environ.get("GROQ_API_KEY", ""),
        help="Get your free API key at console.groq.com",
    )
    model_choice = st.selectbox(
        "Select Free Model",
        options=[
            "openai/gpt-oss-120b",
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
        ],
        index=0,
    )
    st.markdown(
        "[Get a free Groq API Key →](https://console.groq.com/keys)"
    )

# Initialize session state variables
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None
if "submitted" not in st.session_state:
    st.session_state.submitted = False


def generate_quiz(key: str, model: str, topic: str, difficulty: str, num_questions: int):
    """Calls Groq API to generate structured JSON quiz questions."""
    client = Groq(api_key=key)

    prompt = f"""
    Generate a {difficulty} level multiple-choice quiz about "{topic}" with {num_questions} questions.
    Return ONLY a valid JSON object matching this exact schema:
    {{
        "questions": [
            {{
                "question": "Question text here?",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "answer": "Option A",
                "explanation": "Brief explanation of why this is correct."
            }}
        ]
    }}
    Ensure the "answer" value matches one of the strings in "options" verbatim.
    """

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful quiz generator that strictly outputs valid JSON.",
            },
            {"role": "user", "content": prompt},
        ],
        response_format={"type": "json_object"},
        temperature=0.7,
    )

    return json.loads(response.choices[0].message.content)


# Main Quiz Configuration UI
col1, col2 = st.columns([2, 1])
with col1:
    topic = st.text_input("Quiz Topic", placeholder="e.g., Python Basics, Solar System, World War II")
with col2:
    difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"], index=1)

num_questions = st.slider("Number of Questions", min_value=3, max_value=10, value=5)

if st.button("Generate Quiz", type="primary", use_container_width=True):
    if not api_key:
        st.error("Please enter your Groq API key in the sidebar.")
    elif not topic.strip():
        st.warning("Please enter a topic to generate a quiz.")
    else:
        with st.spinner("Generating your quiz..."):
            try:
                st.session_state.quiz_data = generate_quiz(
                    api_key, model_choice, topic, difficulty, num_questions
                )
                st.session_state.submitted = False
            except Exception as e:
                st.error(f"Error generating quiz: {e}")

# Display Interactive Quiz
if st.session_state.quiz_data:
    st.divider()
    questions = st.session_state.quiz_data.get("questions", [])

    with st.form("quiz_form"):
        user_answers = {}
        for idx, q in enumerate(questions):
            st.subheader(f"Q{idx + 1}. {q['question']}")
            user_answers[idx] = st.radio(
                "Choose an answer:",
                options=q["options"],
                key=f"q_{idx}",
                index=None,
                label_visibility="collapsed",
            )
            st.write("")

        submit_btn = st.form_submit_button("Submit Answers", type="primary")
        if submit_btn:
            st.session_state.submitted = True

    # Show Results & Explanations after submission
    if st.session_state.submitted:
        st.divider()
        score = 0
        for idx, q in enumerate(questions):
            chosen = st.session_state.get(f"q_{idx}")
            correct = q["answer"]

            if chosen == correct:
                score += 1
                st.success(f"**Q{idx + 1}: Correct!** ({correct}) — {q['explanation']}")
            else:
                st.error(
                    f"**Q{idx + 1}: Incorrect.** You chose: `{chosen or 'None'}`. "
                    f"Correct answer: **{correct}** — {q['explanation']}"
                )

        st.metric(label="Final Score", value=f"{score} / {len(questions)}")
```[cite: 3]

*(Tip: If you don't see the icon inside the code box, you can also click the **Copy response** icon at the very bottom of this message, below the text, to copy everything to your clipboard at once.)*
