"""One-shot check that the Gemini Interactions API responds."""
from google import genai

MODEL = "gemini-3.5-flash-lite"  # works on the free tier right now; gemini-4-hydrogen returned 503 (high demand)

client = genai.Client()  # reads GEMINI_API_KEY from the environment

interaction = client.interactions.create(
    model=MODEL,
    input="Explain how AI works in a few words",
)
print(interaction.output_text)
