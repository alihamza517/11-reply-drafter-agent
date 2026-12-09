
"""
app.py - Agent ka CHEHRA
Streamlit Web Page / Chat UI
"""

from pathlib import Path

import streamlit as st

import settings
from agent import ask_agent, create_agent
from tools import TOOLS


# ---------------- Page Settings ----------------

st.set_page_config(
    page_title=settings.TITLE,
    page_icon=settings.ICON,
    layout="centered"
)

st.title(f"{settings.ICON} {settings.TITLE}")
st.caption(settings.DESCRIPTION)


# ---------------- Sidebar ----------------

with st.sidebar:

    st.subheader("💡 Yeh poochh kar dekhein")

    for example in settings.EXAMPLES:
        st.markdown(f"- {example}")

    # PDF Upload
    upload_name = getattr(settings, "UPLOAD_FILE", None)

    if upload_name:
        st.divider()

        uploaded = st.file_uploader(
            "📄 Apni PDF upload karein",
            type=["pdf"]
        )

        if uploaded is not None:
            save_path = Path(__file__).parent / upload_name
            save_path.write_bytes(uploaded.getvalue())

            st.success(
                f"'{uploaded.name}' upload ho gayi! Ab sawal poochein."
            )

    st.divider()

    if st.button("🗑️ Nayi chat shuru karein", use_container_width=True):

        # Purani chat aur client clear karein
        for key in ["chat", "client", "messages"]:
            st.session_state.pop(key, None)

        st.rerun()


# ---------------- Agent Initialize ----------------

if "chat" not in st.session_state:

    try:
        # Client aur Chat dono save honge
        client, chat = create_agent(
            settings.SYSTEM_PROMPT,
            TOOLS
        )

        st.session_state.client = client
        st.session_state.chat = chat

        st.session_state.messages = [
            {
                "role": "assistant",
                "content": settings.WELCOME
            }
        ]

    except ValueError as error:
        st.error(str(error))
        st.stop()

    except Exception as error:
        st.error(f"Agent start nahi ho saka: {error}")
        st.stop()


# ---------------- Display Old Messages ----------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ---------------- New User Message ----------------

prompt = st.chat_input("Apna sawal yahan likhein...")

if prompt:

    # User message save karein
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user"):
        st.markdown(prompt)


    # ---------------- Agent Response ----------------

    with st.chat_message("assistant"):

        with st.spinner("🤖 Agent soch raha hai..."):

            try:

                answer, tools_used = ask_agent(
                    st.session_state.chat,
                    prompt
                )

            except Exception as error:

                tools_used = []
                error_text = str(error)
                error_lower = error_text.lower()

                if "429" in error_text or "resource_exhausted" in error_lower:

                    answer = (
                        "⏳ Gemini API ki request limit poori ho gayi hai. "
                        "Kuch der baad dobara koshish karein."
                    )

                elif (
                    "api key" in error_lower
                    or "api_key" in error_lower
                    or "403" in error_text
                    or "401" in error_text
                ):

                    answer = (
                        "🔑 API Key ka masla hai. "
                        "Apni .env file mein GEMINI_API_KEY check karein."
                    )

                elif (
                    "404" in error_text
                    or "not found" in error_lower
                ):

                    answer = (
                        "🤖 Gemini Model nahi mila. "
                        "Apni .env file mein GEMINI_MODEL check karein."
                    )

                elif "client has been closed" in error_lower:

                    answer = (
                        "🔄 Gemini Client band ho gaya hai. "
                        "Nayi chat shuru karein aur dobara koshish karein."
                    )

                else:

                    answer = f"❌ Masla aa gaya: {error_text}"


        # ---------------- Tools Information ----------------

        if tools_used:

            st.caption(
                "🔧 Tools jo agent ne use kiye: "
                + " → ".join(tools_used)
            )


        # ---------------- Display Answer ----------------

        st.markdown(answer)


    # Assistant message save karein
    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )
