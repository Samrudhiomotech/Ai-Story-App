import streamlit as st
from PyPDF2 import PdfReader
from openai import OpenAI

# --- Streamlit Config ---
st.set_page_config(
    page_title="AI Story Editor",
    page_icon="📖",
    layout="wide",
)

# --- Custom Theme ---
st.markdown("""
<style>
html, body, .stApp {
    height: 100%;
    margin: 0;
    font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
    background: #0a0a0a;
    color: #d8c0ff;
}
.block-container {
    max-width: 900px;
    margin: 2rem auto 4rem auto;
    background: transparent;
    padding: 0 2rem;
}
h1, h2, h3, label, .stMarkdown p, .stMarkdown span {
    color: #d8c0ff !important;
    font-weight: 600;
}
.stTextInput > div > div > input,
.stTextArea > div > textarea,
div[data-testid="stFileUploadDropzone"] {
    background-color: #3a0ca3 !important;
    color: #e0d7ff !important;
    border: 1.8px solid #720026 !important;
    border-radius: 12px !important;
    padding: 12px !important;
    font-size: 1rem !important;
    font-weight: 500 !important;
}
div[data-testid="stFileUploadDropzone"] > label {
    color: #e0d7ff !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    padding-left: 6px;
}
.stTextInput > div > div > input:focus,
.stTextArea > div > textarea:focus,
div[data-testid="stFileUploadDropzone"]:focus-within {
    border-color: #9d4edd !important;
    box-shadow: 0 0 10px #9d4edd !important;
}
.stButton > button {
    background-image: linear-gradient(45deg, #7b2ff7, #9d4edd);
    color: #f5e1ff;
    border: none;
    border-radius: 14px;
    padding: 14px 28px;
    font-size: 1.15rem;
    font-weight: 700;
    cursor: pointer;
    width: 100%;
    max-width: 320px;
    margin-top: 1.5rem;
    background-size: 200% 200%;
    background-position: left center;
    box-shadow: 0 4px 15px rgba(157, 77, 221, 0.7);
}
.stButton > button:hover {
    background-position: right center;
    box-shadow: 0 6px 25px rgba(123, 47, 247, 0.9);
}
[data-testid="stSidebar"] {
    background: #21004bdd;
    padding: 1.5rem 2rem;
    font-size: 0.95rem;
    color: #d8c0ff;
    border-radius: 10px;
}
[data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 {
    color: #bb86fc;
}
textarea {
    scrollbar-width: thin;
    scrollbar-color: #9d4edd #3a0ca3;
}
textarea::-webkit-scrollbar {
    width: 8px;
}
textarea::-webkit-scrollbar-track {
    background: #3a0ca3;
    border-radius: 10px;
}
textarea::-webkit-scrollbar-thumb {
    background-color: #9d4edd;
    border-radius: 10px;
}
</style>
""", unsafe_allow_html=True)

# --- Title ---
st.title("AI Story Editor")

# --- Sidebar Instructions ---
with st.sidebar.expander("Instructions", expanded=True):
    st.markdown("""
    **How to use this app:**  
    1. Upload a story file (.txt or .pdf)  
    2. Provide editing instructions  
    3. Click 'Generate Edited Story'  
    4. View or download the rewritten version  

    ---
    **Note:**  
                
    **Examples:**  
    - Make the ending more emotional  
    - Change the ending to a surprise twist  
    - Replace the sad ending with a happy one  
    - Turn the ending into a cliffhanger  
    """)

# --- API Key and Model ---
st.header("OpenAI Configuration")
api_key = st.text_input("Enter OpenAI API Key", type="password")
model_choice = st.selectbox("Choose GPT model", ["gpt-4", "gpt-3.5-turbo"])

# --- File Upload ---
st.header("Upload Your Story")
uploaded_file = st.file_uploader("Upload .txt or .pdf", type=["txt", "pdf"])
story_text = ""

if uploaded_file:
    if uploaded_file.type == "application/pdf":
        pdf = PdfReader(uploaded_file)
        story_text = "\n\n".join(page.extract_text() for page in pdf.pages if page.extract_text())
    else:
        story_text = uploaded_file.read().decode("utf-8")

# --- Instruction ---
st.header("Editing Instructions")
instruction = st.text_area("Describe how you'd like the story's ending to be edited", height=100)

# --- GPT Call Function ---
def edit_story_ending_with_gpt(story, instruction, model="gpt-4", api_key=None):
    if not api_key:
        return "Missing API key."

    # Split story: keep last 500 words (or 20%)
    words = story.split()
    total_words = len(words)
    split_point = max(total_words - 500, int(0.8 * total_words))

    story_main = " ".join(words[:split_point])
    story_ending = " ".join(words[split_point:])

    prompt = f"""You are a creative story editor. Rewrite only the **ending** of this story based on the user's instruction. Do not change the rest of the story.

User instruction:
{instruction}

Ending to be edited:
\"\"\"{story_ending}\"\"\"

Return the rewritten ending only."""

    try:
        client = OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful and creative story editor."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=1024,
        )
        new_ending = response.choices[0].message.content.strip()
        full_story = story_main + "\n\n" + new_ending
        return full_story
    except Exception as e:
        return f"Error calling OpenAI API:\n{e}"

# --- Generate Button ---
st.header("Generate Edited Story")
if st.button("Generate Edited Story"):
    if not story_text or not instruction or not api_key:
        st.warning("Please upload a story, enter instructions, and provide your API key.")
    else:
        with st.spinner("AI is rewriting your story's ending..."):
            edited_story = edit_story_ending_with_gpt(story_text, instruction, model=model_choice, api_key=api_key)
        st.session_state["original_story"] = story_text
        st.session_state["edited_story"] = edited_story
        st.success("Ending rewritten successfully!")

# --- View and Download ---
if "edited_story" in st.session_state:
    st.subheader("View Stories")
    if st.checkbox("Show Original Story"):
        st.text_area("Original Story", st.session_state["original_story"], height=300)
    if st.checkbox("Show Edited Story", value=True):
        st.text_area("Edited Story", st.session_state["edited_story"], height=400)
        st.download_button(
            label="Download Edited Story",
            data=st.session_state["edited_story"].encode("utf-8"),
            file_name="edited_story.txt",
            mime="text/plain",
        )
