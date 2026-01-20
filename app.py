import streamlit as st
from google import genai
import os
from dotenv import load_dotenv
from PIL import Image

# Load API key
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")

# Configure page settings
st.set_page_config(
    page_title="Interactive AI Assistant for Education",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Remove default title to prevent duplication with custom HTML title
# st.title("🎓 Interactive AI Assistant for Education") 

if not api_key:
    st.error("❌ API Key not found. Please set GEMINI_API_KEY in your .env file.")
    st.info("Example .env content:\nGEMINI_API_KEY=your_api_key_here")
    st.stop()

@st.cache_resource
def get_client(api_key):
    return genai.Client(api_key=api_key)

try:
    client = get_client(api_key)
except Exception as e:
    st.error(f"❌ Failed to configure Gemini API: {str(e)}")
    st.stop()

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- Custom CSS ---
st.markdown("""
<style>
    /* Global Background - Midnight Blue */
    .stApp {
        background: linear-gradient(180deg, #020024 0%, #090979 35%, #00d4ff 100%); /* Fallback */
        background: linear-gradient(to bottom right, #0a0e27, #151b3d); /* Deep Midnight Blue */
        color: #ECECF1;
    }
    
    /* Sidebar Background - Darker Midnight */
    section[data-testid="stSidebar"] {
        background-color: #050714;
        color: #ECECF1;
    }
    
    /* Hide Default Header/Footer */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Fix weird white bottom bar */
    section[data-testid="stBottom"] {
        background-color: #0a0e27;
    }
    
    /* Input Box Styles */
    .stTextInput > div > div > input {
        background-color: #1a1f36;
        color: white;
        border: 1px solid #2d3652;
        border-radius: 12px;
    }
    
    /* Chat Input Specific Styles */
    .stChatInput textarea {
        background-color: #1a1f36 !important;
        color: white !important;
        border: 1px solid #2d3652 !important;
        caret-color: white !important;
    }
    
    /* Placeholder Color */
    .stChatInput textarea::placeholder {
        color: #a0a0a0 !important;
    }
    
    /* Chat Message Styles */
    .stChatMessage {
        background-color: transparent;
        border-bottom: 1px solid #1a1f36;
    }
    
    /* User Message Style */
    .stChatMessage[data-testid="stChatMessage"]:nth-child(odd) {
        background-color: rgba(75, 0, 130, 0.1); /* Slight Indigo Tint */
    }
    
    /* Buttons - Indigo Blue Accent */
    .stButton > button {
        background: linear-gradient(90deg, #4B0082 0%, #300055 100%); /* Indigo Gradient */
        color: white;
        border: 1px solid #6a0dad;
        border-radius: 20px;
        transition: transform 0.1s ease, box-shadow 0.2s ease;
    }
    .stButton > button:hover {
        transform: scale(1.02);
        box-shadow: 0 4px 12px rgba(75, 0, 130, 0.6);
        color: white;
        border-color: #8a2be2;
    }
    
    /* Suggestion Chips */
    .suggestion-btn {
        background-color: #1a1f36;
        border: 1px solid #2d3652;
        border-radius: 16px;
        padding: 8px 16px;
        margin: 5px;
        color: #b0b0b0;
        cursor: pointer;
        display: inline-block;
        transition: all 0.2s;
        text-align: center;
        width: 100%; /* Full width in their columns */
    }
    .suggestion-btn:hover {
        background-color: #4B0082; /* Indigo Hover */
        border-color: #8a2be2;
        color: white;
    }
    
    /* Fonts */
    body {
        font-family: 'Inter', sans-serif;
    }
    
    /* Custom Title Style */
    .custom-title {
        text-align: center !important;
        background: -webkit-linear-gradient(45deg, #00d2ff, #3a7bd5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 3em;
        font-weight: bold;
        padding-bottom: 20px;
        margin: 0 auto;
        width: 100%;
    }
    .custom-subtitle {
        text-align: center;
        color: #a0a0a0;
        font-size: 1.2em;
        margin-bottom: 30px;
    }
</style>
""", unsafe_allow_html=True)

# --- Sidebar Configuration ---
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Model Selection
    model_id = st.selectbox(
        "Select Model",
        ["gemini-flash-latest", "gemini-2.0-flash-exp", "gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"],
        index=0,
        help="Choose the AI model. 'flash-latest' is fast and stable."
    )
    
    # Image Upload
    uploaded_file = st.file_uploader("📸 Upload Image (Math/Diagrams)", type=["jpg", "jpeg", "png"])
    
    # System Instructions
    system_instruction = st.text_area(
        "System Instructions",
        value="You are a helpful AI assistant.",
        height=100,
        placeholder="e.g., You are a pirate...",
        help="Define how the AI should behave."
    )
    
    # Temperature Slider
    temperature = st.slider(
        "Creativity (Temperature)",
        min_value=0.0,
        max_value=2.0,
        value=1.0,
        step=0.1,
        help="Higher values make output more random, lower values more deterministic."
    )
    
    st.divider()
    
    # Export Chat
    chat_log = "\n".join([f"{msg['role'].upper()}: {msg['content']}" for msg in st.session_state.messages if isinstance(msg['content'], str)])
    st.download_button("💾 Download Chat Logs", chat_log, file_name="chat_history.txt")
    
    # Clear Chat Button
    if st.button("🗑️ Clear Conversation", type="primary"):
        st.session_state.messages = []
        st.rerun()

# Title with custom HTML for centering and gradient
st.markdown('<h1 class="custom-title">🎓 Interactive AI Assistant<br>for Education</h1>', unsafe_allow_html=True)

# Display chat messages from history on app rerun
if not st.session_state.messages:
    # Empty State - Welcome Screen
    st.markdown('<div class="custom-subtitle">👋 Welcome! I\'m here to help you learn and explore.</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🧪 Explain Photosynthesis"):
            st.session_state.messages.append({"role": "user", "content": "Explain Photosynthesis like I'm 10 years old."})
            st.rerun()
        if st.button("🧮 Solve a Calculus problem"):
            st.session_state.messages.append({"role": "user", "content": "Give me a basic calculus problem and solve it step-by-step."})
            st.rerun()
    with col2:
        if st.button("� Summarize French Revolution"):
            st.session_state.messages.append({"role": "user", "content": "Summarize the key events of the French Revolution."})
            st.rerun()
        if st.button("💻 Review my Python code"):
            st.session_state.messages.append({"role": "user", "content": "I have some Python code. Can you review it for best practices?"})
            st.rerun()

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# React to user input
if prompt := st.chat_input("What is on your mind?"):
    # Display user message in chat message container
    st.chat_message("user").markdown(prompt)
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})

    try:
        # Display assistant response in chat message container
        with st.chat_message("assistant"):
            config = {
                "temperature": temperature,
            }
            
            # Prepare contents - handle image if present
            content_parts = [prompt]
            if uploaded_file:
                image = Image.open(uploaded_file)
                content_parts.append(image)
                # Display uploaded image in chat
                st.image(image, caption="Uploaded Image", use_container_width=True)
            
            response = client.models.generate_content(
                model=model_id,
                contents=content_parts,
                config=genai.types.GenerateContentConfig(
                    temperature=temperature,
                    system_instruction=system_instruction
                )
            )
            st.markdown(response.text)
            
        # Add assistant response to chat history
        st.session_state.messages.append({"role": "assistant", "content": response.text})
    except Exception as e:
        st.error(f"❌ An error occurred: {str(e)}")
