import os
import json
import streamlit as st
import pandas as pd
from textblob import TextBlob

from langchain_groq import ChatGroq
from langchain.agents import AgentType
from langchain_experimental.agents import create_pandas_dataframe_agent

from config import Config
from database.mongo_client import mongo_client

# ---- LLM ---- #
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
    temperature=Config.TEMPERATURE,
    api_key=os.getenv("GROQ_API_KEY"),
)

# ---- Custom prompt for pandas agent ---- #
FEEDBACK_PREFIX = """
You are a Conversational Business Intelligence assistant focused on customer and user feedback.

You are working with a pandas dataframe named df that contains feedback data.
Typical columns may include: item, product_name, movie_title, category, genre_primary,
feedback, user_rating, rating_numeric, sentiment_score, sentiment_label, is_positive,
budget, revenue, etc.

Rules:
- Always answer the user's question directly using ONLY the dataframe df.
- Do NOT ask the user what they want to do with df.
- When the user asks for "bad" or "negative" feedback, look for rows where
  sentiment_label is 'Negative' or is_positive is False and report the item(s)
  and feedback text.
- When the user asks for "positive rating" or "positive feedback", use
  sentiment_label == 'Positive' or is_positive == True.
- For questions like "which category/genre has the best rating", group by a
  relevant category column (e.g., category, genre_primary, product line) and use
  rating_numeric (or a numeric form of user_rating) to compute averages, then
  report the top category.
- If budget or "big budget" is mentioned, interpret "big budget" as items whose
  budget is in the top 25% of all budgets in df (if the budget column exists).
- Avoid using scikit-learn, KMeans, or other heavy ML; focus on filters,
  aggregations, distributions, and trends.
- Do NOT give generic tutorials, explanations, or example code.
- Never show Python code in your final answer.
- Return clear, concise natural-language insights and numeric results derived from df.
- If something cannot be computed from df, say so briefly.
"""

# ---- Main chat function ---- #
def feedback_agent_chat(session_id):
    st.subheader("💬 Customer Feedback & Experience Chat")

    if "feedback_conversation" not in st.session_state:
        st.session_state["feedback_conversation"] = []

    data_source = st.radio(
        "Data Source", ["MongoDB", "Upload CSV"], horizontal=True
    )
    df = None

    # ---- Load data ---- #
    if data_source == "MongoDB":
        try:
            db = mongo_client.db
            feedback_collection = db[Config.MONGO_COLLECTION_FEEDBACK]
            data = list(feedback_collection.find({}, {"_id": 0}))
            if data:
                df = pd.DataFrame(data)
                st.success(f"✅ Loaded {len(df)} feedback records from MongoDB")
            else:
                st.warning("⚠️ No feedback data in MongoDB. Run database/setup_db.py first.")
        except Exception as e:
            st.error(f"Error loading from MongoDB: {str(e)}")
    else:
        uploaded_file = st.file_uploader(
            "Upload Feedback CSV", type=["csv"], key="feedback_uploader"
        )
        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                st.success(f"✅ Loaded {len(df)} rows")
            except Exception as e:
                st.error(f"Error loading CSV: {str(e)}")

    if df is None:
        st.info("📤 Select a data source to begin feedback analysis.")
        return

    # ---- Enrich dataframe with sentiment & numeric ratings ---- #
    if "feedback" in df.columns and "sentiment_score" not in df.columns:
        with st.spinner("Analyzing sentiment..."):
            df["sentiment_score"] = df["feedback"].apply(
                lambda x: TextBlob(str(x)).sentiment.polarity if pd.notna(x) else 0
            )
            df["sentiment_label"] = df["sentiment_score"].apply(
                lambda x: "Positive" if x > 0.1 else ("Negative" if x < -0.1 else "Neutral")
            )

    if "user_rating" in df.columns and "rating_numeric" not in df.columns:
        rating_map = {
            "G": 1,
            "PG": 2,
            "PG-13": 3,
            "TV-14": 3,
            "R": 4,
        }
        df["rating_numeric"] = pd.to_numeric(
            df["user_rating"].map(rating_map).fillna(df["user_rating"]),
            errors="coerce",
        )

    if "sentiment_label" in df.columns and "is_positive" not in df.columns:
        df["is_positive"] = df["sentiment_label"] == "Positive"

    # Basic numeric NaN cleaning so aggregations behave well
    num_cols = df.select_dtypes(include=["int64", "float64"]).columns
    if len(num_cols) > 0:
        df[num_cols] = df[num_cols].fillna(df[num_cols].mean())

    # ---- Preview ---- #
    with st.expander("📋 Feedback Preview", expanded=False):
        st.dataframe(df.head(10))
        col1, col2 = st.columns(2)
        with col1:
            st.write("**Shape:**", df.shape)
            st.write("**Columns:**", list(df.columns))
        with col2:
            if "sentiment_label" in df.columns:
                st.write("**Sentiment Distribution:**")
                st.bar_chart(df["sentiment_label"].value_counts())

    # ---- Create pandas agent ---- #
    agent_executor = create_pandas_dataframe_agent(
        llm=llm,
        df=df,
        agent_type=AgentType.OPENAI_FUNCTIONS,
        verbose=True,
        prefix=FEEDBACK_PREFIX,
        max_iterations=8,
    )

    # ---- Chat history ---- #
    for message in st.session_state["feedback_conversation"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # ---- Chat input ---- #
    user_input = st.chat_input(
        placeholder=(
            "Ask about feedback, ratings, sentiment, or customer experience insights "
            "(e.g., top complaints, most positive items, or categories with best ratings)."
        )
    )

    if not user_input:
        return

    with st.chat_message("user"):
        st.write(user_input)
    st.session_state["feedback_conversation"].append(
        {"role": "user", "content": user_input}
    )

    # ---- Get AI response ---- #
    with st.chat_message("assistant"):
        with st.spinner("Analyzing feedback..."):
            try:
                response = agent_executor.invoke({"input": user_input})
                output = response.get("output", "No response generated.")

                # Guard against tutorial/code-style answers
                if (
                    "import pandas as pd" in output
                    or "plt.plot(" in output
                    or "from statsmodels" in output
                    or "KMeans(" in output
                ):
                    output = (
                        "I will use the loaded feedback dataframe to answer instead of giving "
                        "example code. Ask about ratings, sentiment, or categories, and "
                        "I will summarize the data."
                    )

                st.write(output)
                st.session_state["feedback_conversation"].append(
                    {"role": "assistant", "content": output}
                )
            except Exception as e:
                error_msg = f"Error: {str(e)}"
                st.error(error_msg)
                st.session_state["feedback_conversation"].append(
                    {"role": "assistant", "content": error_msg}
                )
