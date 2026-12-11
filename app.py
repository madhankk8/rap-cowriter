import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic
from langchain_core.prompts import ChatPromptTemplate

# Load the API key from the .env file
load_dotenv()

if not os.getenv("ANTHROPIC_API_KEY"):
    raise SystemExit("API key not found. Check your .env file.")

# Connect to Claude (2000 tokens = room for thinking + a full verse)
llm = ChatAnthropic(model="claude-haiku-5-5", max_tokens=2000)

# The prompt template: fixed instructions + {slots} for your input
prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are a rap lyric co-writer. Take inspiration from the Indian rapper "
     "KR$NA's style: sharp wordplay, multi-syllable rhymes, confident punchlines "
     "and fast flow. Always write clean, original lyrics and never copy or quote "
     "real lyrics. Return only the lyrics."),
    ("human",
     "Write an 8-bar rap verse about: {topic}\n"
     "Vibe: {vibe}\n"
     "my_bars: My own bars to continue from: {my_bars}")
])

# Chain: fill the template, then send it to Claude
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


print("🎤 Rap Lyric Co-Writer (type 'quit' to exit)\n")

while True:
    topic = input("Topic: ").strip()
    if topic.lower() == "quit":
        print("Peace out! ✌️")
        break
    
    if not topic:  # NEW: empty topic = no API call
        print("Please type a topic first (or 'quit' to exit).\n")  # NEW
        continue  # NEW: jump back to the start of the loop
    
    if not any(ch.isalpha() for ch in topic):
        print("Please use some words in your topic, not just numbers or symbols")
        continue
    vibe = input("Vibe (e.g. motivational, savage, chill): ").strip() or "confident"

    my_bars = input("Your own bars (optional, press enter to skip): ").strip() or "none"
        
    print("\n✍️  Writing...\n")
    response = chain.invoke({"topic": topic, "vibe": vibe , "my_bars": my_bars})

    print(get_text(response))

    if response.response_metadata.get("stop_reason") == "max_tokens":
        print("\n⚠️  The verse was cut off. Try raising max_tokens.")

    print("\n" + "-" * 40 + "\n")