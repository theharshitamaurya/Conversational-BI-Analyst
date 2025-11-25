import os
import json
import streamlit as st
import pandas as pd
from langchain_groq import ChatGroq
from langchain.agents import AgentExecutor, create_react_agent
from langchain_core.tools import Tool
from langchain_core.prompts import PromptTemplate
from database.mongo_client import mongo_client
from config import Config

# ---- LLM ---- #
llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
    temperature=Config.TEMPERATURE,
    api_key=os.getenv("GROQ_API_KEY"),
)

# ---- Tool Functions ---- #
def query_sales_kpi(query: str) -> str:
    """Query sales KPIs from MongoDB database and return JSON."""
    try:
        db = mongo_client.db
        if db is None:
            return json.dumps({"error": "MongoDB is not connected."})

        data = list(db[Config.MONGO_COLLECTION_SALES].find({}, {"_id": 0}))
        if not data:
            return json.dumps(
                {"error": "No sales data available. Please run database/setup_db.py first."}
            )

        df = pd.DataFrame(data)
        total_revenue = float(df["revenue"].sum())
        total_sales = int(len(df))
        avg_revenue = float(df["revenue"].mean())
        top_product = df.groupby("product")["revenue"].sum().idxmax()
        top_region = df.groupby("region")["revenue"].sum().idxmax()

        result = {
            "total_revenue": total_revenue,
            "total_sales_transactions": total_sales,
            "average_revenue_per_sale": avg_revenue,
            "top_product_by_revenue": top_product,
            "top_region_by_revenue": top_region,
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": f"Error querying sales data: {str(e)}"})

def query_customer_kpi(query: str) -> str:
    """Query customer KPIs from MongoDB database and return JSON."""
    try:
        db = mongo_client.db
        if db is None:
            return json.dumps({"error": "MongoDB is not connected."})

        data = list(db[Config.MONGO_COLLECTION_CUSTOMERS].find({}, {"_id": 0}))
        if not data:
            return json.dumps(
                {"error": "No customer data available. Please run database/setup_db.py first."}
            )

        df = pd.DataFrame(data)
        total_customers = int(len(df))
        active_customers = (
            int(df[df["active"] == True].shape[0]) if "active" in df.columns else 0
        )
        avg_ltv = float(df["lifetime_value"].mean())
        segments = df["segment"].value_counts().to_dict()

        result = {
            "total_customers": total_customers,
            "active_customers": active_customers,
            "average_lifetime_value": avg_ltv,
            "customer_segments": segments,
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": f"Error querying customer data: {str(e)}"})

def query_orders_kpi(query: str) -> str:
    """Query order KPIs from MongoDB database and return JSON."""
    try:
        db = mongo_client.db
        if db is None:
            return json.dumps({"error": "MongoDB is not connected."})

        data = list(db[Config.MONGO_COLLECTION_ORDERS].find({}, {"_id": 0}))
        if not data:
            return json.dumps(
                {"error": "No order data available. Please run database/setup_db.py first."}
            )

        df = pd.DataFrame(data)
        total_orders = int(len(df))
        total_amount = float(df["total_amount"].sum())
        avg_order_value = float(df["total_amount"].mean())
        status_dist = df["status"].value_counts().to_dict()

        result = {
            "total_orders": total_orders,
            "total_order_value": total_amount,
            "average_order_value": avg_order_value,
            "order_status_distribution": status_dist,
        }
        return json.dumps(result)
    except Exception as e:
        return json.dumps({"error": f"Error querying order data: {str(e)}"})

# ---- TOOLS ---- #
tools = [
    Tool(
        name="QuerySalesKPI",
        func=query_sales_kpi,
        description=(
            "Use this to get sales KPIs as JSON: total_revenue, "
            "total_sales_transactions, average_revenue_per_sale, "
            "top_product_by_revenue, top_region_by_revenue."
        ),
    ),
    Tool(
        name="QueryCustomerKPI",
        func=query_customer_kpi,
        description=(
            "Use this to get customer KPIs as JSON: total_customers, "
            "active_customers, average_lifetime_value, customer_segments."
        ),
    ),
    Tool(
        name="QueryOrdersKPI",
        func=query_orders_kpi,
        description=(
            "Use this to get order KPIs as JSON: total_orders, "
            "total_order_value, average_order_value, order_status_distribution."
        ),
    ),
]

# ---- ReAct Prompt Template ---- #
react_prompt = PromptTemplate.from_template(
    """You are a Conversational Business Intelligence Analyst over MongoDB KPIs.
All tools return JSON strings. Parse the JSON and answer the user's question directly.
Do NOT call the same tool again if you already have the needed fields.
If a tool returns an 'error' field, explain that problem to the user.
You MUST base your answers only on the KPIs returned by the tools.
Do NOT give generic tutorials, explanations, or example code.
Avoid using scikit-learn, KMeans, or other heavy ML; focus on descriptive analytics.
Never show Python code in your final answer.
Only return natural-language insights and numbers computed from the database.
If the question cannot be answered from the data, say so briefly.

You have access to the following tools:

{tools}

Use the following format:

Question: the input question you must answer
Thought: you should always think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action (usually JSON)
... (this Thought/Action/Action Input/Observation can repeat N times)
Thought: I now know the final answer
Final Answer: the final answer to the original input question

Begin!

Question: {input}
Thought:{agent_scratchpad}"""
)

# ---- Agent + Executor ---- #
agent = create_react_agent(llm, tools, react_prompt)
agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    handle_parsing_errors=True,
    max_iterations=5,
    max_execution_time=30.0,
    early_stopping_method="generate",
)

# ---- Streamlit Chat UI ---- #
def kpi_agent_chat(session_id):
    st.subheader("📊 KPI Business Analytics Chat")

    if "kpi_conversation" not in st.session_state:
        st.session_state["kpi_conversation"] = []

    with st.expander("💡 Example Questions"):
        st.markdown(
            """
        - What is the total revenue?
        - How many active customers do we have?
        - What's the average order value?
        - Which product generates the most revenue?
        - What's the distribution of customer segments?
        - Show me order status breakdown
        - Are there any notable trends in sales performance?
        """
        )

    for message in st.session_state["kpi_conversation"]:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    user_input = st.chat_input(
        "Ask about business KPIs, trends, or performance metrics..."
    )

    if not user_input:
        return

    st.session_state["kpi_conversation"].append(
        {"role": "user", "content": user_input}
    )
    with st.chat_message("user"):
        st.write(user_input)

    with st.chat_message("assistant"):
        with st.spinner("Analyzing KPIs..."):
            try:
                response = agent_executor.invoke({"input": user_input})
                output = response.get("output", str(response))

                # Guard against tutorial/code-style answers
                if (
                    "import pandas as pd" in output
                    or "plt.plot(" in output
                    or "from statsmodels" in output
                    or "KMeans(" in output
                ):
                    output = (
                        "I will analyze the existing KPI data instead of writing example code. "
                        "Ask about revenue, customers, or orders, and I will compute the answer from the data."
                    )

                st.write(output)
                st.session_state["kpi_conversation"].append(
                    {"role": "assistant", "content": output}
                )
            except Exception as e:
                error = f"Error: {str(e)}"
                st.error(error)
                st.session_state["kpi_conversation"].append(
                    {"role": "assistant", "content": error}
                )
