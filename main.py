import streamlit as st
import os
from groq import Groq
import time
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("API_KEY")

print(API_KEY)


client = Groq(api_key=os.getenv(""))
MODEL = "openai/gpt-oss-20b"

st.set_page_config(
    page_title="Personality Development Session",
    layout="centered"
)

#SESSION INIT 
if "history" not in st.session_state:
    st.session_state.history = []

if "question" not in st.session_state:
    st.session_state.question = ""

if "started" not in st.session_state:
    st.session_state.started = False


if "question_generated" not in st.session_state:
    st.session_state.question_generated = False

if "messages" not in st.session_state:
    st.session_state.messages = []

if "start_time" not in st.session_state:
    st.session_state.start_time=None

if "time_up" not in st.session_state:
    st.session_state.time_up=False

st.title("Personality Development Session")

@st.fragment(run_every="1s")
def show_timer():

    if not st.session_state.started or not st.session_state.start_time:
        return

    elapsed = int(time.time() - st.session_state.start_time)
    remaining = max(0, 300 - elapsed)

    mins = remaining // 60
    secs = remaining % 60

    st.markdown(f"## ⏳ Time Remaining: {mins:02d}:{secs:02d}")

    if remaining <= 0:
        st.session_state.time_up = True
        st.error("Time is up! Session ended.")

if "welcome_shown" not in st.session_state:
    st.session_state.welcome_shown = False

if not st.session_state.welcome_shown:
    st.info(
        " Welcome! I'm your Personality Development Coach. "
        "I'll guide you step by step to understand yourself better through questions and reflection."
    )
    st.session_state.welcome_shown = True

#FORM 
with st.form("Know Yourself"):
    st.markdown("## Know Yourself")
    c1 = st.multiselect("", [
        "Strength & Weakness",
        "Personality Traits",
        "Core Values",
        "Self-Confidence",
        "Self-Awareness",
        "Personal Reflection"
    ])

    st.markdown("## First Impression & Personal Presence")
    c2 = st.multiselect("", [
        "Body Language",
        "Voice & Tone",
        "Dressing For Occasions",
        "Eye Contact",
        "Professional Etiquette"
    ])

    st.markdown("## Thinking & Decision Making")
    c3 = st.multiselect("", [
        "Critical Thinking",
        "Logical Thinking",
        "Creative Thinking",
        "Handling Uncertainty",
        "Making Confident Decisions"
    ])

    st.markdown("## Hobbies & Interests")
    c4 = st.multiselect("", [
        "Singing",
        "Writing Poems",
        "Art & Craft",
        "Reading Books",
        "Dancing"
    ])

    submitted = st.form_submit_button("Continue")

#  VALIDATION 
if submitted:

    if not (c1 and c2 and c3 and c4):
        st.error("Please select at least one option in each section.")
        st.stop()

    st.session_state.started = True
    st.session_state.start_time=time.time()
    st.session_state.time_up=False

    user_profile = f"""
    Know Yourself: {c1}
    First Impression: {c2}
    Thinking: {c3}
    Hobbies: {c4}
    """

    st.session_state.messages = [
        {
            "role": "system",
            "content": (
                "You are a personality development coach. "
                "First greet the user warmly. Then ask ONLY ONE question."
            )
        },
        {
            "role": "user",
            "content": f"User profile:\n{user_profile}\nStart session."
        }
    ]

    # 👋 welcome message shown in UI + model context
    welcome_msg = (
        " Welcome to your Personality Development Session!\n\n"
        "I’ll guide you step by step with thoughtful questions "
        "to help you understand yourself better."
    )

    st.session_state.messages.append({
        "role": "assistant",
        "content": welcome_msg
    })

    # 🤖 API CALL (FIRST QUESTION)
    response = client.chat.completions.create(
        model=MODEL,
        messages=st.session_state.messages
    )

    question = response.choices[0].message.content

    st.session_state.messages.append({
        "role": "assistant",
        "content": question
    })

    st.session_state.question = question
    st.session_state.question_generated = True

    st.rerun()


#  UI OUTPUT 
# ---------------- TIMER ----------------
# Refresh page every second

if st.session_state.started and st.session_state.question_generated:

    show_timer()      # <-- Add this line

    st.success("Welcome! Let's begin your journey.")
    st.info(st.session_state.question)

    answer = st.text_area(
              "Your Answer",
               key="answer",
               height=220
)
    if not st.session_state.time_up and st.button("Next Question"):
        
        user_answer=st.session_state.answer

        if not user_answer.strip():
            st.error("Please write a meaningful answer.")
            st.stop()

        st.session_state.messages.append({
            "role": "user",
            "content": user_answer
        })
        
        response = client.chat.completions.create(
            model=MODEL,
            messages=st.session_state.messages
        )

        next_question = response.choices[0].message.content

        st.session_state.messages.append({
            "role": "assistant",
            "content": next_question
        })

        st.session_state.question = next_question
        
        del st.session_state["answer"]
        st.rerun()

if st.session_state.time_up:

    st.warning("Session ended! Generating AI feedback...")

    # INIT FLAG SAFELY
    if "feedback_generated" not in st.session_state:
        st.session_state.feedback_generated = False

    # GENERATE ONLY ONCE
    if not st.session_state.feedback_generated:

        feedback_prompt = [
            {
                "role": "system",
                "content": (
                    "You are an expert communication and personality coach. "
                    "Analyze the FULL conversation between user and assistant. "
                    "Give feedback ONLY about the user's communication.\n\n"

                    "Focus on:\n"
                    "1. Clarity of expression\n"
                    "2. Depth of thinking\n"
                    "3. Emotional awareness\n"
                    "4. Consistency\n"
                    "5. Strengths\n"
                    "6. Weaknesses\n"
                    "7. Behavioral patterns\n"
                    "8. Actionable improvement steps\n\n"

                    "Be honest, specific, and avoid generic praise."
                )
            },
            {
                "role": "user",
                "content": "Analyze the user's communication based on the full conversation."
            }
        ]

        response = client.chat.completions.create(
            model=MODEL,
            messages=st.session_state.messages + feedback_prompt
        )

        st.session_state.ai_feedback = response.choices[0].message.content
        st.session_state.feedback_generated = True

    # DISPLAY RESULT (IMPORTANT)
    if st.session_state.feedback_generated:
        st.success("AI Communication Feedback Report")
        st.markdown(st.session_state.ai_feedback)