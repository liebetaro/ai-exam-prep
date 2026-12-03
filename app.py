import streamlit as st
from google import genai
from pypdf import PdfReader

st.set_page_config(page_title="AI Exam Prep Assistant", page_icon="📚", layout="centered")

st.title("📚 AI Exam Prep Assistant")
st.write("Upload lecture PDFs or paste messy notes to generate revision summaries and exam MCQs.")

# Sidebar for API key (falls back to Streamlit Secrets when hosted online)
api_key = st.sidebar.text_input("Enter Gemini API Key", type="password")
if not api_key and "GEMINI_API_KEY" in st.secrets:
    api_key = st.secrets["GEMINI_API_KEY"]

language = st.sidebar.selectbox("Output Language", ["English", "Nepali", "Mixed (English + Nepali)"])

# Input options: PDF upload or raw text
uploaded_file = st.file_uploader("Upload Lecture Notes (PDF)", type=["pdf"])
notes_text = st.text_area("Or paste your notes here:", height=180)

if st.button("Generate Study Guide", type="primary"):
    if not api_key:
        st.error("Please enter your Gemini API Key in the left sidebar.")
    else:
        source_text = ""
        if uploaded_file is not None:
            reader = PdfReader(uploaded_file)
            for page in reader.pages:
                source_text += page.extract_text() or ""
        if notes_text.strip():
            source_text += "\n" + notes_text.strip()

        if not source_text.strip():
            st.warning("Please upload a PDF or paste some notes first.")
        else:
            with st.spinner("Analyzing notes and creating exam questions..."):
                try:
                    client = genai.Client(api_key=api_key)
                    prompt = f"""
                    You are an expert NEB Grade 12 and undergraduate tutor in Nepal.
                    Analyze the following study notes and respond in {language}.

                    Provide:
                    1. **Quick Revision Summary** (5 concise bullet points)
                    2. **Key Definitions & Formulas** (important terms explained simply)
                    3. **3 Exam-Style MCQs** (with 4 options each, followed by the correct answer and a 1-line explanation at the bottom)

                    Notes:
                    {source_text[:15000]}
                    """
                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt,
                    )
                    st.markdown(response.text)
                except Exception as e:
                    st.error(f"Error: {e}")