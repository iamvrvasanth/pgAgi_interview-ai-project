from app.llm.gemini import GeminiClient


gemini = GeminiClient()


response = gemini.generate(
    "Explain supervised learning in three simple sentences."
)


print("========== GEMINI RESPONSE ==========\n")
print(response)