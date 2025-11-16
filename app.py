import streamlit as st
from rag import init, generate_answer

# Page config
st.set_page_config(
    page_title="YouTube Chat Assistant", page_icon="🎥", layout="centered"
)

# Custom CSS for WhatsApp-style chat
st.markdown(
    """
<style>
    .user-message {
        background-color: #DCF8C6;
        color: #010101;
        padding: 10px 15px;
        border-radius: 15px;
        margin: 5px 0;
        max-width: 70%;
        float: right;
        clear: both;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }
    .ai-message {
        background-color: #FFFFFF;
        color:#313313;
        padding: 10px 15px;
        border-radius: 15px;
        margin: 5px 0;
        max-width: 70%;
        float: left;
        clear: both;
        box-shadow: 0 1px 2px rgba(0,0,0,0.1);
    }
    .chat-container {
        padding: 10px;
        overflow-y: auto;
    }
    .message-wrapper {
        overflow: hidden;
        margin-bottom: 10px;
    }
    .stTextInput > div > div > input {
        border-radius: 20px;
    }
</style>
""",
    unsafe_allow_html=True,
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "video_initialized" not in st.session_state:
    st.session_state.video_initialized = False

if "current_url" not in st.session_state:
    st.session_state.current_url = ""

# Title
st.title("🎥 YouTube Chat Assistant")
st.caption("Chat with any YouTube video!")

# URL Input Section
with st.container():
    url = st.text_input(
        "Enter YouTube URL:",
        placeholder="https://www.youtube.com/watch?v=...",
        key="url_input",
    )

    col1, col2 = st.columns([1, 5])
    with col1:
        if st.button("Load Video", type="primary"):
            if url:
                with st.spinner("Processing video... This may take a moment."):
                    try:
                        init(url)
                        st.session_state.video_initialized = True
                        st.session_state.current_url = url
                        st.session_state.messages = []  # Clear previous chat
                        st.success("✅ Video loaded successfully!")
                    except Exception as e:
                        st.error(f"❌ Error loading video: {str(e)}")
            else:
                st.warning("⚠️ Please enter a YouTube URL")

    with col2:
        if st.session_state.video_initialized:
            st.info(
                f"📹 Currently chatting with: {st.session_state.current_url[:50]}..."
            )

st.divider()

# Chat Interface
if st.session_state.video_initialized:
    # Display chat messages
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.messages:
            if message["role"] == "user":
                st.markdown(
                    f'<div class="message-wrapper"><div class="user-message">👤 {message["content"]}</div></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="message-wrapper"><div class="ai-message">🤖 {message["content"]}</div></div>',
                    unsafe_allow_html=True,
                )

    # Chat input
    user_input = st.chat_input("Ask a question about the video...")

    if user_input:
        # Add user message to chat
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Generate AI response
        with st.spinner("Thinking..."):
            try:
                ai_response = generate_answer(user_input)
                st.session_state.messages.append(
                    {"role": "assistant", "content": ai_response}
                )
            except Exception as e:
                error_msg = f"Sorry, I encountered an error: {str(e)}"
                st.session_state.messages.append(
                    {"role": "assistant", "content": error_msg}
                )

        # Rerun to display new messages
        st.rerun()

else:
    st.info("👆 Please enter a YouTube URL and click 'Load Video' to start chatting!")

# Footer
st.divider()
st.caption("Built with ❤️ using LangChain + Streamlit")
