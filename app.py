
import os
import json
from flask import Flask, request, render_template
import google.generativeai as genai

# --- Setup Gemini ---
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    raise RuntimeError("GEMINI_API_KEY is not set. Run: export GEMINI_API_KEY='your-key'")

genai.configure(api_key=API_KEY)

MODEL_NAME = "models/gemini-2.5-flash"  # fast & good; you listed this as available
model = genai.GenerativeModel(MODEL_NAME)

# --- Load your site table (pages) ---
PAGES_PATH = "data/pages.json"
if not os.path.exists(PAGES_PATH):
    raise RuntimeError("data/pages.json not found. Create it with your URLs, titles, descriptions, summaries.")

with open(PAGES_PATH, "r") as f:
    PAGES = json.load(f)

# --- Flask app ---
app = Flask(__name__)

@app.route("/")
def ok():
    return "LLM 404 handler is running. Try a fake URL like /prcing or /prodcuts to see suggestions."

# 404 handler that asks Gemini for alternative links
@app.errorhandler(404)
def not_found(e):
    broken_url = request.path

    # keep prompt small if you have lots of pages (send first N)
    pages_sample = PAGES[:100]

    # Ask Gemini to output a tiny HTML <ul> list with ONLY urls from pages_sample
    prompt = f"""
You are a website assistant. A user hit a 404 at: {broken_url}

You are given a list of valid pages with fields: url, title, description, summary.
Only suggest URLs that exist in the provided list. If nothing is a good fit, include "/" (Homepage).

Return exactly this format:
<ul>
  <li><a href="/some-url">Human-friendly Title</a></li>
  ...
</ul>

Pages (JSON):
{json.dumps(pages_sample, ensure_ascii=False)}
"""

    try:
        resp = model.generate_content(prompt)
        suggestions_html = resp.text.strip()
        # Light sanity fallback: if model returned nothing useful, show homepage
        if "<li>" not in suggestions_html:
            suggestions_html = '<ul><li><a href="/">Homepage</a></li></ul>'
    except Exception as ex:
        # If anything goes wrong, fail gracefully with a basic suggestion
        print("Gemini error:", ex)
        suggestions_html = '<ul><li><a href="/">Homepage</a></li></ul>'

    return render_template("404.html", broken_url=broken_url, suggestions_html=suggestions_html), 404


if __name__ == "__main__":
    # debug=True auto-reloads on save while developing
    app.run(debug=True)

