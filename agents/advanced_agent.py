# agents/advanced_agent.py
import streamlit as st
import pandas as pd
# from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
import json
from langchain_experimental.agents import create_pandas_dataframe_agent
from config import Config
import os

# llm = ChatOpenAI(
#     model=Config.MODEL_NAME,
#     temperature=Config.TEMPERATURE,
#     api_key=Config.OPENAI_API_KEY,  # <- use api_key, not openai_api_key
# )
# llm = ChatOpenAI(
#     model=os.getenv("OPENROUTER_MODEL", "openai/gpt-5.1"),
#     api_key=os.getenv("OPENROUTER_API_KEY"),
#     base_url="https://openrouter.ai/api/v1",
#     temperature=Config.TEMPERATURE,
# )

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),  # updated live model
    temperature=Config.TEMPERATURE,
    api_key=os.getenv("GROQ_API_KEY"),
)


def advanced_agent_chat(session_id):
    st.subheader("🔬 Advanced Analytics & ML Chat")
    
    # Initialize conversation history
    if 'advanced_conversation' not in st.session_state:
        st.session_state['advanced_conversation'] = []
    
    # File uploader
    uploaded_file = st.file_uploader("Upload CSV for Advanced ML Analysis", type=['csv'], key='advanced_uploader')
    
    if uploaded_file:
        try:
            # Read CSV
            df = pd.read_csv(uploaded_file)
            st.success(f"✅ Loaded {len(df)} rows and {len(df.columns)} columns")
            
            # Show preview
            with st.expander("📋 Data Preview", expanded=False):
                st.dataframe(df.head(10))
                
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**Shape:**", df.shape)
                    st.write("**Columns:**", list(df.columns))
                    st.write("**Numeric Columns:**", list(df.select_dtypes(include=['number']).columns))
                with col2:
                    st.write("**Data Types:**")
                    st.write(df.dtypes)
                    st.write("**Missing Values:**")
                    st.write(df.isnull().sum())
            
            # Advanced analysis info
            st.info("""
            💡 **Advanced Analytics Capabilities:**
            - Clustering (K-means, DBSCAN)
            - Regression Analysis
            - Time Series Forecasting
            - Correlation Analysis
            - Statistical Tests
            - Feature Engineering
            """)
            
            # Create pandas agent with dangerous code enabled for ML
            agent_executor = create_pandas_dataframe_agent(
                llm, 
                df, 
                agent_type="openai-tools",
                verbose=True,
                allow_dangerous_code=True,
                handle_parsing_errors=True
            )
            
            # Display chat history
            for message in st.session_state['advanced_conversation']:
                with st.chat_message(message["role"]):
                    st.write(message["content"])
            
            # Chat input with examples
            user_input = st.chat_input(
                placeholder="Ask complex questions, e.g., 'Cluster customers by behavior' or 'Forecast next quarter revenue'"
            )
            
            if user_input:
                # Display user message
                with st.chat_message("user"):
                    st.write(user_input)
                st.session_state['advanced_conversation'].append({"role": "user", "content": user_input})
                
                # Get AI response
                with st.chat_message("assistant"):
                    with st.spinner("Running advanced analysis..."):
                        try:
                            response = agent_executor.invoke({'input': user_input})
                            output = response.get('output', 'No response generated.')
                            st.write(output)
                            st.session_state['advanced_conversation'].append({"role": "assistant", "content": output})
                        except Exception as e:
                            error_msg = f"Error: {str(e)}"
                            st.error(error_msg)
                            st.session_state['advanced_conversation'].append({"role": "assistant", "content": error_msg})
        
        except Exception as e:
            st.error(f"Error loading CSV: {str(e)}")
    
    else:
        st.info("📤 Upload data to enable advanced ML queries and analysis.")
        
        # Show example use cases
        with st.expander("📚 Example Use Cases"):
            st.markdown("""
            **Clustering:**
            - "Group customers into 3 segments based on purchase behavior"
            - "Find natural clusters in the data using K-means"
            
            **Regression:**
            - "Build a linear regression model to predict sales"
            - "What factors most influence revenue?"
            
            **Time Series:**
            - "Forecast next 3 months revenue"
            - "Detect seasonality patterns in sales data"
            
            **Statistical Analysis:**
            - "Test correlation between price and demand"
            - "Run hypothesis test on conversion rates"
            """)
