import streamlit as st

from pdf_processor import extract_text_from_pdf
from search_engine import search_documents


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="PDF Chat Assistant",
    page_icon="📄",
    layout="centered"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown(
    """
    <style>

    .main-title {
        text-align: center;
        font-size: 38px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        color: #777;
        margin-bottom: 30px;
    }

    .source-box {
        padding: 12px;
        border-radius: 8px;
        background-color: #f5f5f5;
        margin-top: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.markdown(
    '<div class="main-title">📄 PDF Chat Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Ask questions and find answers from your PDF</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "pages" not in st.session_state:
    st.session_state.pages = []

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.header("📄 Document")

    uploaded_file = st.file_uploader(
        "Upload a PDF",
        type=["pdf"]
    )

    if uploaded_file:

        if st.button("Process PDF", use_container_width=True):

            with st.spinner("Reading PDF..."):

                pages = extract_text_from_pdf(uploaded_file)

                st.session_state.pages = pages
                st.session_state.chat_history = []

            if pages:

                st.success("PDF processed successfully!")

            else:

                st.error(
                    "No readable text was found in this PDF."
                )

    if st.session_state.pages:

        st.divider()

        st.write(
            f"📑 Pages loaded: "
            f"{len(st.session_state.pages)}"
        )

        if st.button(
            "Clear Document",
            use_container_width=True
        ):

            st.session_state.pages = []
            st.session_state.chat_history = []

            st.rerun()


# --------------------------------------------------
# CHAT HISTORY
# --------------------------------------------------

for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.write(message["content"])

        if "sources" in message:

            for source in message["sources"]:

                st.caption(
                    f"📄 Source: Page {source['page']}"
                )


# --------------------------------------------------
# QUESTION INPUT
# --------------------------------------------------

question = st.chat_input(
    "Ask something about your PDF..."
)


# --------------------------------------------------
# PROCESS QUESTION
# --------------------------------------------------

if question:

    # Check whether PDF exists

    if not st.session_state.pages:

        st.warning(
            "Please upload and process a PDF first."
        )

    else:

        # Display user question

        with st.chat_message("user"):

            st.write(question)

        # Save question

        st.session_state.chat_history.append(
            {
                "role": "user",
                "content": question
            }
        )

        # Search PDF

        results = search_documents(
            question,
            st.session_state.pages,
            top_k=3
        )

        # Display answer

        with st.chat_message("assistant"):

            if results:

                st.write(
                    "Here is the most relevant "
                    "information I found in your PDF:"
                )

                for result in results:

                    st.markdown(
                        f"**Page {result['page']}**"
                    )

                    st.write(
                        result["text"]
                    )

                    st.divider()

                st.caption(
                    "The response above is retrieved "
                    "directly from your uploaded PDF."
                )

                # Save assistant response

                st.session_state.chat_history.append(
                    {
                        "role": "assistant",
                        "content": (
                            "Relevant information found "
                            "in the PDF."
                        ),
                        "sources": results
                    }
                )

            else:

                no_answer = (
                    "I couldn't find relevant information "
                    "in the uploaded PDF."
                )

                st.write(no_answer)

                st.session_state.chat_history.append(
                    {
                        "role": "assistant",
                        "content": no_answer
                    }
                )