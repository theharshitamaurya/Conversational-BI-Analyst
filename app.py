# app.py (Main Streamlit app)
import streamlit as st
from config import Config
from agents.kpi_agent import kpi_agent_chat
from agents.csv_agent import csv_agent_chat
from agents.feedback_agent import feedback_agent_chat
from agents.advanced_agent import advanced_agent_chat
from utils.memory import initialize_memory

# Mode definitions
MODES = {
    "📊 KPI Analytics": kpi_agent_chat,
    "📈 CSV Analysis": csv_agent_chat,
    "💬 Feedback Analysis": feedback_agent_chat,
    "🔬 Advanced Analytics": advanced_agent_chat
}

# Page configuration
st.set_page_config(
    page_title="Conversational BI Analyst",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        font-weight: 700;
        color: #1f77b4;
        margin-bottom: 1rem;
    }
    .info-box {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Main title
st.markdown('<h1 class="main-header">🤖 Conversational Business Intelligence Analyst</h1>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/000000/artificial-intelligence.png", width=80)
    st.title("Navigation")
    
    # Mode selection
    mode = st.radio(
        "Select Analysis Mode",
        list(MODES.keys()),
        help="Choose the type of analysis you want to perform"
    )
    
    st.divider()
    
    # Information
    st.subheader("ℹ️ About")
    st.markdown("""
    This AI-powered analyst helps you:
    - Query business KPIs
    - Analyze CSV data
    - Process customer feedback
    - Perform advanced analytics
    """)
    
    st.divider()
    
    # Connection status
    st.subheader("🔗 Connection Status")
    try:
        from database.mongo_client import mongo_client
        collections = mongo_client.list_collections()
        st.success(f"✅ MongoDB Connected")
        st.caption(f"Collections: {len(collections)}")
    except Exception as e:
        st.error("❌ MongoDB Disconnected")
        st.caption(str(e))
    
    st.divider()
    
    # Session info
    if 'session_id' in st.session_state:
        st.caption(f"Session: {st.session_state['session_id'][:8]}...")
    
    # Clear conversation button
    if st.button("🗑️ Clear Conversation", use_container_width=True):
        # Clear all conversation histories
        keys_to_clear = ['kpi_conversation', 'csv_conversation', 'feedback_conversation', 'advanced_conversation']
        for key in keys_to_clear:
            if key in st.session_state:
                st.session_state[key] = []
        st.success("Conversation cleared!")
        st.rerun()

# Main content area
# Display mode-specific description
mode_descriptions = {
    "📊 KPI Analytics": "💼 Chat with your MongoDB business database to explore KPIs, trends, and insights.",
    "📈 CSV Analysis": "📁 Upload CSV files and ask data questions conversationally.",
    "💬 Feedback Analysis": "💭 Analyze text feedback and customer sentiment with AI-powered insights.",
    "🔬 Advanced Analytics": "🧪 Run clustering, regression, forecasting, and other ML analyses via chat."
}

st.info(mode_descriptions[mode])

# Initialize session
if 'session_id' not in st.session_state:
    st.session_state['session_id'] = initialize_memory()

# Run selected chat agent
try:
    MODES[mode](st.session_state['session_id'])
except Exception as e:
    st.error(f"Error running agent: {str(e)}")
    st.exception(e)

# Footer
st.divider()
st.caption("🚀 Built with LangChain, OpenAI, Streamlit & MongoDB | Conversational BI Analyst v1.0")
