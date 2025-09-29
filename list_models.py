import os
import google.generativeai as genai

api_key = os.environ.get("GEMINI_API_KEY")
genai.configure(api_key=api_key)

print("Listing available models...\n")
for model in genai.list_models():
    print(model.name)

