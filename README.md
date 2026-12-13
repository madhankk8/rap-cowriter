# 🎤 Rap Lyric Co-Writer

A Gen AI app that writes rap verses from a topic you type or say out loud.
Built for the Gen AI Academy using LangChain, Claude and Streamlit.

## Features

- **Type or speak your topic:** voice input is turned into text with faster-whisper, running locally
- **Sidebar controls:** number of bars (4–16), intensity (Light / Hard / Savage) and language (English, Tamil-English mix, Hindi-English mix)
- **Vibe picker:** confident, motivational, savage, chill
- **Continue your own bars:** paste a few lines and the app writes new bars that follow on
- **Input checks:** empty or symbols-only topics are caught before any API call

## Tech stack

- Python 3.11
- LangChain (`ChatPromptTemplate`, `ChatAnthropic`, `invoke`)
- Claude (`claude-haiku-5-5`) by Anthropic
- Streamlit for the web UI
- faster-whisper for speech-to-text

## Setup

1. **Clone the repo**

   ```bash
   git clone https://github.com/madhankk8/rap-cowriter.git
   cd rap-cowriter
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\Activate
   # Mac/Linux
   source venv/bin/activate
   ```

3. **Install the packages**

   ```bash
   pip install -r requirements.txt
   ```

4. **Add your API key.** Copy `.env.example` to a new file named `.env` and add your key:

   ```
   ANTHROPIC_API_KEY=your-anthropic-api-key-here
   HF_HUB_DISABLE_SYMLINKS_WARNING=1
   ```

   > This app uses Claude, so it needs an **Anthropic** API key (not OpenAI).

5. **Run the app**

   ```bash
   streamlit run app.py
   ```

   It opens in your browser at `http://localhost:8501`.

## How to use

1. Type a topic, or click the mic and say one.
2. Pick a vibe, and optionally paste some of your own bars.
3. Set bars, intensity and language in the sidebar.
4. Click **Write bars**.

## Notes

- **First voice recording is slow:** it downloads the Whisper speech model (about 140 MB) once.
- **Hugging Face warnings** about `HF_TOKEN` or symlinks may appear in the terminal. They're harmless.
- **Voice works best in English.** The small Whisper model is less accurate with Tamil or mixed speech.

## Future scope

- RAG with a vector database (Pinecone) so it writes in my own style from my past diss tracks
- Metadata filters (theme, intensity, punchline type) for more targeted retrieval
- A larger Whisper model for better Tamil voice input
- Save verses, regenerate and download as a text file
