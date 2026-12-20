import json
import urllib.parse
import urllib.request

import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Research Assistant", page_icon="🔎")
st.title("🔎 Research Assistant")
st.write("Topic likhein. Agent Wikipedia se dhoond kar Roman Urdu mein khulasa dega.")

API_KEY = st.secrets["GEMINI_API_KEY"]
MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-2.5-flash"]
client = genai.Client(api_key=API_KEY)


def search_wikipedia(query: str) -> str:
    """Wikipedia par query search karta hai aur top 3 articles ka khulasa deta hai."""
    url = (
        "https://en.wikipedia.org/w/api.php?action=query&format=json"
        "&generator=search&gsrlimit=3&prop=extracts&exintro=1"
        "&explaintext=1&exsentences=6&gsrsearch=" + urllib.parse.quote(query)
    )
    req = urllib.request.Request(url, headers={"User-Agent": "MyResearchAgent/1.0"})
    with urllib.request.urlopen(req, timeout=15) as r:
        data = json.load(r)
    pages = data.get("query", {}).get("pages", {})
    text = "\n\n".join(f"{p['title']}: {p.get('extract', '')}" for p in pages.values())
    return text or "Kuch nahi mila"


config = types.GenerateContentConfig(
    system_instruction=(
        "Tum ek Research Assistant ho. User ke topic ke liye pehle "
        "search_wikipedia tool use karo (English keywords ke saath). "
        "Phir mile hue maloomat se Roman Urdu mein 5 ahem points aur "
        "aakhir mein 1 line ka nateeja likho."
    ),
    tools=[search_wikipedia],
)


def research(topic):
    last_error = None
    for model in MODELS:
        try:
            response = client.models.generate_content(
                model=model, contents=topic, config=config
            )
            return response.text
        except Exception as e:
            last_error = e
    return f"Error aaya: {last_error}"


topic = st.text_input("Topic (English mein behtar):")
if st.button("Research karo") and topic.strip():
    with st.spinner("Agent kaam kar raha hai..."):
        answer = research(topic)
    st.markdown(answer)