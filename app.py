import os
from dotenv import load_dotenv
from langchain_anthropic import ChatAnthropic

# Load the API key from the .env file
load_dotenv()

if not os.getenv("ANTHROPIC_API_KEY"):
    raise SystemExit("API key not found. Check your .env file.")

# Connect to Claude (1000 tokens = room for thinking + the answer)
llm = ChatAnthropic(model="claude-haiku-5-5", max_tokens=1000)

# Send one test message, inspired by KR$NA's style
response = llm.invoke(
    "Take inspiration from the Indian rapper KR$NA's style: sharp wordplay, "
    "multi-syllable rhymes, confident punchlines and fast flow. "
    "Write one short, clean, original rap line about learning Python at midnight. "
    "Do not copy or quote any of his real lyrics."
)

# Pull out only the text parts (skip the thinking part)
if isinstance(response.content, str):
    verse = response.content
else:
    verse = "".join(
        block.get("text", "")
        for block in response.content
        if isinstance(block, dict) and block.get("type") == "text"
    )

print(verse if verse else "(No text came back - see stop reason below)")

# Debug info: why Claude stopped + how many tokens were used
print("\nStop reason:", response.response_metadata.get("stop_reason"))
print("Tokens used:", response.usage_metadata)