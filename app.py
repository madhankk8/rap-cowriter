import io
import os
import streamlit as st
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

# ---------- Setup ----------
load_dotenv()

st.set_page_config(page_title="Rap Lyric Co-Writer", page_icon="🎤")

if not os.getenv("ANTHROPIC_API_KEY"):
    st.error("API key not found. Check your .env file.")
    st.stop()

llm = ChatAnthropic(model="claude-haiku-5-5", max_tokens=4000)

prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are a rap lyric co-writer. Take inspiration from the Indian rapper "
     "KR$NA's style: sharp wordplay, multi-syllable rhymes, confident punchlines "
     "and fast flow. Always write clean, original lyrics and never copy or quote "
     "real lyrics. Write one bar per line. Return only the lyrics: no title, "
     "no labels, no markdown."),
    ("human",
     "Write a {bars}-bar rap verse about: {topic}\n"
     "Vibe: {vibe}\n"
     "Intensity: {intensity}\n"
     "Language: {language}\n"
     "{my_bars_instruction}")
])

chain = prompt | llm


def get_text(response):
    """Pull out only the text parts of Claude's reply (skip the thinking part)."""
    if isinstance(response.content, str):
        return response.content
    return "".join(
        block.get("text", "")
        for block in response.content
        if isinstance(block, dict) and block.get("type") == "text"
    )


# ---------- Voice: speech-to-text ----------
@st.cache_resource  # load the model once, not on every click
def load_whisper():
    from faster_whisper import WhisperModel
    return WhisperModel("base", device="cpu", compute_type="int8")


@st.cache_data  # same recording = reuse the text, don't transcribe again
def transcribe(audio_bytes):
    model = load_whisper()
    segments, _info = model.transcribe(io.BytesIO(audio_bytes), language="en")
    return " ".join(segment.text.strip() for segment in segments).strip()


# ---------- Sidebar controls ----------
st.sidebar.header("🎛️ Controls")

bars = st.sidebar.select_slider("Number of bars", options=[4, 8, 12, 16], value=8)

intensity = st.sidebar.radio(
    "Intensity",
    ["Light", "Hard", "Savage"],
    index=1,
)

LANGUAGE_RULES = {
    "English": "Write fully in English.",
    "Tamil-English mix": (
        "Mix Tamil and English roughly 50/50, like Tanglish rap. "
        "Use full English phrases in most lines, not just single English words. "
        "Write Tamil words in English letters."
    ),
    "Hindi-English mix": (
        "Mix Hindi and English roughly 50/50, like Hinglish rap. "
        "Use full English phrases in most lines, not just single English words. "
        "Write Hindi words in English letters."
    ),
}

language = st.sidebar.selectbox("Language", list(LANGUAGE_RULES.keys()))

# ---------- Main page ----------
st.title("🎤 Rap Lyric Co-Writer")
st.caption(f"Type or say a topic, and I'll drop {bars} bars.")

topic = st.text_input("Topic", placeholder="e.g. proving the haters wrong")

# NEW: mic recorder
voice = st.audio_input("🎙️ Or say your topic")

spoken_topic = ""
if voice:
    with st.spinner("Listening..."):
        spoken_topic = transcribe(voice.getvalue())
    if spoken_topic:
        st.info(f"🗣️ Heard: {spoken_topic}")
    else:
        st.warning("Couldn't catch that. Try recording again a bit louder.")

vibe = st.selectbox("Vibe", ["confident", "motivational", "savage", "chill"])
my_bars = st.text_area("Your own bars (optional)", placeholder="Drop a few lines to continue from...")

if st.button("✍️ Write bars", type="primary"):
    # NEW: typed topic wins; if the box is empty, use the spoken one
    topic = topic.strip() or spoken_topic
    my_bars = my_bars.strip()

    if not topic:
        st.warning("Please type or say a topic first.")
    elif not any(ch.isalpha() for ch in topic):
        st.warning("Please use some words in your topic, not just numbers or symbols.")
    else:
        if my_bars:
            my_bars_instruction = (
                f"Continue from these bars of mine (don't repeat them, "
                f"write {bars} new bars that follow on):\n{my_bars}"
            )
        else:
            my_bars_instruction = "Start fresh."

        with st.spinner("Writing..."):
            response = chain.invoke({
                "topic": topic,
                "vibe": vibe,
                "bars": bars,
                "intensity": intensity,
                "language": LANGUAGE_RULES[language],
                "my_bars_instruction": my_bars_instruction,
            })

        st.subheader("Your verse")
        st.text(get_text(response))

        if response.response_metadata.get("stop_reason") == "max_tokens":
            st.warning("The verse was cut off. Try raising max_tokens.")