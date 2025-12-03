import streamlit as st
import sys, os
sys.path.insert(0, os.getcwd())
from main import ai_process_input

st.set_page_config(page_title="AI Health Assistant", layout="wide")

st.title("🧠 AI Medical–Fitness–Nutrition Assistant")
st.subheader("We don’t chit-chat — we resolve your query clearly and guide you forward.")
if "messages" not in st.session_state:
    st.session_state.messages = []

# display chat
for m in st.session_state.messages:
    if m["role"] == "user":
        st.markdown(f"**🧑 You:** {m['text']}")
    else:
        st.markdown(f"**🤖 Assistant:** {m['text']}")

# user input
user_input = st.text_input("Type a message")

if st.button("Send", type="primary"):
    if user_input.strip() != "":
        st.session_state.messages.append({"role":"user", "text":user_input})

        with st.spinner("Processing..."):
            response = ai_process_input(user_input)

        st.session_state.messages.append({"role":"assistant", "text":response})
        st.rerun()

# file upload
uploaded = st.file_uploader("Upload file...", type=["jpg","jpeg","png","pdf"], key="uploader")

if uploaded:
    file_path = f"user_uploads/{uploaded.name}"

    # Run only on new file
    if st.session_state.get("last_uploaded_file") != file_path:
        st.session_state.last_uploaded_file = file_path

        with open(file_path, "wb") as f:
            f.write(uploaded.getbuffer())

        st.session_state.messages.append({"role":"user", "text":f"📎 Uploaded file {file_path}"})

        with st.spinner("Processing file..."):
            response = ai_process_input(f"FILE_PATH={file_path}")

        st.session_state.messages.append({"role":"assistant", "text":response})
        st.rerun()

