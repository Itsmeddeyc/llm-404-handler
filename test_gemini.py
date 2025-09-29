import os
import google.generativeai as genai

# Get your API key from the environment
api_key = os.environ.get("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set. Run: export GEMINI_API_KEY='your-key'")

# Configure Gemini client
genai.configure(api_key=api_key)

# Choose a model (fast + cheap is flash)
model = genai.GenerativeModel("models/gemini-2.5-flash")

# Send a simple test prompt
response = model.generate_content("Hello Gemini! Can you confirm you're working?")

print("Gemini says:")
print(response.text)


