import urllib.parse

import streamlit as st
from google import genai
from google.genai import types

st.set_page_config(page_title="Fiverr Seller Finder", page_icon="🧑‍💻")
st.title("🧑‍💻 Fiverr Seller Finder")
st.write("Apni zaroorat likhein. Agent Fiverr ke search links aur seller chunne ki guide banayega.")

API_KEY = st.secrets["GEMINI_API_KEY"]
MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-2.5-flash"]
client = genai.Client(api_key=API_KEY)


def fiverr_search_links(keywords: list[str], pro_only: bool = False) -> str:
    """Har English keyword ke liye Fiverr search link banata hai."""
    lines = []
    for k in keywords:
        url = "https://www.fiverr.com/search/gigs?query=" + urllib.parse.quote(k)
        if pro_only:
            url += "&pro=true"
        lines.append(f"{k}: {url}")
    return "\n".join(lines)


config = types.GenerateContentConfig(
    system_instruction=(
        "Tum Fiverr par web developer dhoondne mein madad karne wala assistant ho. "
        "User ki zaroorat samjho, 3 se 4 English keywords chuno aur "
        "fiverr_search_links tool chalao. Phir Roman Urdu mein jawab do: "
        "1) Search links, har ek markdown clickable link ki shakal mein. "
        "2) Seller chunte waqt 6 cheezein check karne ki chhoti list "
        "(reviews, portfolio, delivery time, revisions, seller level, response time). "
        "3) Seller ko bhejne ke liye English mein chhota professional message. "
        "Kisi seller ka naam, rating ya price khud se mat banao, sirf tool ke links do."
    ),
    tools=[fiverr_search_links],
)


def ask(text):
    last_error = None
    for model in MODELS:
        try:
            r = client.models.generate_content(model=model, contents=text, config=config)
            return r.text
        except Exception as e:
            last_error = e
    return f"Error aaya: {last_error}"


need = st.text_area("Aap ko kya banwana hai? (jitni detail dein utna behtar)")
budget = st.text_input("Budget (optional), jaise $100")

if st.button("Sellers dhoondo") and need.strip():
    with st.spinner("Agent kaam kar raha hai..."):
        answer = ask(f"Zaroorat: {need}\nBudget: {budget or 'nahi bataya'}")
    st.markdown(answer)
