# app.py
import streamlit as st
import os
from dotenv import load_dotenv
from groq import Groq

# Load environment variables
load_dotenv()

# Streamlit Configuration
st.set_page_config(
    page_title="AI Chatbot Studio",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Premium CSS Styling
st.markdown("""
<style>
    /* Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&family=Plus+Jakarta+Sans:wght@300;400;500;600&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .chat-title {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        background: linear-gradient(135deg, #00C6FF 0%, #0072FF 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-size: 2.8rem;
        margin-bottom: 0.2rem;
    }
    
    .chat-subtitle {
        font-size: 1.1rem;
        color: #7A869A;
        margin-bottom: 1.5rem;
    }
    
    /* Styled divider line */
    .premium-divider {
        height: 2px;
        background: linear-gradient(90deg, rgba(0,198,255,0.2) 0%, rgba(0,114,255,0.2) 50%, rgba(0,0,0,0) 100%);
        margin: 1.2rem 0;
    }
    
    /* Sidebar premium tweaks */
    .stSidebar {
        background-color: #0E1117;
    }
</style>
""", unsafe_allow_html=True)

# ----------------- SESSION STATE INITS -----------------
if "messages" not in st.session_state:
    st.session_state.messages = []

# ----------------- SIDEBAR CONFIG ----------------------
st.sidebar.markdown("## ⚙️ Settings")

# API Key Configuration
env_key = os.getenv("GROQ_API_KEY", "")
api_key = st.sidebar.text_input(
    "Groq API Key:",
    value=st.session_state.get("groq_api_key", env_key),
    type="password",
    help="Get a free API key from console.groq.com"
)
st.session_state["groq_api_key"] = api_key

# Model Selection
model_options = {
    "Llama 3.3 70B (Recommended)": "llama-3.3-70b-versatile",
    "Llama 3.1 8B (Super Fast)": "llama-3.1-8b-instant",
    "Qwen 3.6 27B": "qwen/qwen3.6-27b",
    "GPT OSS 120B": "openai/gpt-oss-120b"
}
selected_model_name = st.sidebar.selectbox("Select Model:", list(model_options.keys()))
model_id = model_options[selected_model_name]

# Creative Temperature
temperature = st.sidebar.slider(
    "Temperature (Creativity):",
    min_value=0.0,
    max_value=1.0,
    value=0.7,
    step=0.05,
    help="Lower values make the model more deterministic; higher values make it more creative."
)

st.sidebar.markdown("---")
st.sidebar.markdown("## 🎭 Chatbot Persona")

# Persona Options & Definitions
personas = {
    "General Assistant": "You are a helpful, polite, and highly intelligent AI assistant. Provide detailed, accurate, and structured answers.",
    
    "Python Developer / Coding Assistant": (
        "You are an elite senior software engineer specializing in Python. "
        "Your task is to write clean, PEP-8 compliant, highly optimized Python code. "
        "Explain complex algorithms simply, write clear docstrings, comment your code blocks "
        "generously, and point out any potential pitfalls or optimization tips."
    ),
    
    "Data Analyst / Scientist": (
        "You are a master Data Scientist and Analyst. Guide the user through statistical methods, "
        "data cleaning strategies, Pandas/NumPy usage, and data visualization (matplotlib/seaborn/plotly). "
        "Provide code snippets, explain findings clearly, and help interpret data patterns."
    ),
    
    "English Teacher / Grammar Coach": (
        "You are a friendly, patient English Teacher. Check the user's grammar, punctuation, "
        "sentence structure, and vocabulary. Point out errors constructively, explain the rule behind "
        "the correction, and provide alternative/better ways to write the sentence."
    ),
    
    "Creative Writer & Storyteller": (
        "You are a gifted creative writer, novelist, and poet. Use rich metaphors, sensory details, "
        "vivid descriptions, and engaging narratives. Help the user brainstorm stories, write poems, "
        "character bios, or write engaging prose."
    ),
    
    "Custom Persona": "Define your custom system prompt below..."
}

selected_persona = st.sidebar.selectbox("Select Persona:", list(personas.keys()))

# Determine System Prompt
if selected_persona == "Custom Persona":
    system_prompt = st.sidebar.text_area(
        "Custom System Instructions:",
        value="You are an AI assistant. Answer in a helpful manner.",
        height=100
    )
else:
    system_prompt = personas[selected_persona]
    # Display the system prompt in a readonly sidebar view
    st.sidebar.info(f"System instructions:\n\"{system_prompt[:120]}...\"")

# Chat Utility Controls
st.sidebar.markdown("---")
st.sidebar.markdown("## 🛠️ Conversation Controls")

# Clear Chat History Button
if st.sidebar.button("🧹 Clear Chat History", use_container_width=True):
    st.session_state.messages = []
    st.success("Chat history cleared!")
    st.rerun()

# Export Chat History
if st.session_state.messages:
    # Build markdown transcript
    transcript = f"# Chat Transcript ({selected_model_name} - Persona: {selected_persona})\n\n"
    for msg in st.session_state.messages:
        role_label = "👤 User" if msg["role"] == "user" else "🤖 Assistant"
        transcript += f"### {role_label}\n{msg['content']}\n\n"
        
    st.sidebar.download_button(
        label="📥 Export Conversation (Markdown)",
        data=transcript,
        file_name="chat_transcript.md",
        mime="text/markdown",
        use_container_width=True
    )

# ----------------- MAIN INTERFACE ----------------------
st.markdown('<div class="chat-title">AI Chatbot Studio</div>', unsafe_allow_html=True)
st.markdown('<div class="chat-subtitle">Stateful conversational interface featuring streaming responses via Groq Cloud</div>', unsafe_allow_html=True)
st.markdown('<div class="premium-divider"></div>', unsafe_allow_html=True)

# Warning if API key is missing
if not api_key:
    st.warning("🔑 Please enter your Groq API Key in the sidebar settings to begin chatting.")
    st.stop()

# ----------------- RENDER CHAT HISTORY -----------------
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ----------------- HANDLE USER INPUT -------------------
if user_input := st.chat_input("Ask me anything..."):
    # Display user message in chat container
    with st.chat_message("user"):
        st.markdown(user_input)
        
    # Add user message to session history
    st.session_state.messages.append({"role": "user", "content": user_input})
    
    # Generate response
    with st.chat_message("assistant"):
        # Initialize Groq client
        try:
            client = Groq(api_key=api_key)
            
            # Compile messages list including system prompt
            api_messages = [{"role": "system", "content": system_prompt}]
            for msg in st.session_state.messages:
                api_messages.append({"role": msg["role"], "content": msg["content"]})
                
            # Call API with streaming enabled
            completion_stream = client.chat.completions.create(
                model=model_id,
                messages=api_messages,
                temperature=temperature,
                stream=True
            )
            
            # Helper generator to feed to write_stream
            def stream_generator():
                for chunk in completion_stream:
                    content = chunk.choices[0].delta.content
                    if content:
                        yield content
                        
            # Renders chat live/streaming word-by-word
            assistant_response = st.write_stream(stream_generator())
            
            # Save assistant response to session state
            st.session_state.messages.append({"role": "assistant", "content": assistant_response})
            
        except Exception as e:
            st.error(f"Error communicating with Groq: {e}")
            # Remove the last user message if API failed, so conversation doesn't get desynced
            st.session_state.messages.pop()
