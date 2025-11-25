# Conversational Business Intelligence Analyst

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![LangChain](https://img.shields.io/badge/LangChain-Latest-green.svg)
![MongoDB](https://img.shields.io/badge/MongoDB-6.0+-brightgreen.svg)

## 📋 Overview

An intelligent, conversational KPI and data analysis chatbot for business scenarios, built using LangChain, OpenAI, Streamlit, and MongoDB. It leverages Large Language Models (LLMs) to enable natural language queries over business data, supporting database-backed analytics, ad hoc CSV analysis, customer feedback sentiment analysis, and advanced ML operations.

## ✨ Features

- **🎯 KPI Analytics**: Query MongoDB business database for KPIs, trends, and insights
- **📊 CSV Analysis**: Upload and analyze CSV files conversationally
- **💬 Feedback Analysis**: Customer sentiment analysis with TextBlob integration
- **🔬 Advanced Analytics**: ML capabilities including clustering, regression, and forecasting
- **💾 Persistent Memory**: Conversation history maintained across sessions
- **🎨 Modern UI**: Clean, intuitive Streamlit interface
- **🔗 MongoDB Integration**: Full NoSQL database support with sample data

## 🏗️ Architecture

```
Conversational-BI-Analyst/
│
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── config.py                       # Configuration settings
├── .env.example                    # Environment variables template
├── README.md                       # Project documentation
│
├── agents/
│   ├── __init__.py
│   ├── kpi_agent.py               # KPI Analytics agent (MongoDB)
│   ├── csv_agent.py               # CSV upload & analysis agent
│   ├── feedback_agent.py          # Feedback analysis agent
│   └── advanced_agent.py          # Advanced analytics agent
│
├── database/
│   ├── __init__.py
│   ├── mongo_client.py            # MongoDB connection manager
│   └── setup_db.py                # Database initialization script
│
└── utils/
    ├── __init__.py
    └── memory.py                  # Conversation memory management
```

## 🚀 Technology Stack

| Category | Technologies |
|----------|-------------|
| **Frontend** | Streamlit |
| **LLM Framework** | LangChain, LangChain Experimental |
| **AI Model** | OpenAI GPT-3.5/GPT-4 |
| **Database** | MongoDB |
| **Data Analysis** | Pandas, NumPy |
| **ML Libraries** | Scikit-learn |
| **NLP** | TextBlob |
| **Visualization** | Plotly, Matplotlib, Seaborn |

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- MongoDB installed and running locally (or MongoDB Atlas account)
- OpenAI API key

### Setup Steps

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/Conversational-BI-Analyst.git
cd Conversational-BI-Analyst
```

2. **Create virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Setup environment variables**
```bash
cp .env.example .env
# Edit .env and add your OpenAI API key and MongoDB URI
```

5. **Initialize MongoDB with sample data**
```bash
python database/setup_db.py
```

6. **Run the application**
```bash
streamlit run app.py
```

## ⚙️ Configuration

Create a `.env` file in the root directory:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here
MODEL_NAME=gpt-3.5-turbo
TEMPERATURE=0.7

# MongoDB Configuration
MONGO_URI=mongodb://localhost:27017/
MONGO_DB_NAME=business_intelligence_db

# Collection Names
MONGO_COLLECTION_SALES=sales
MONGO_COLLECTION_CUSTOMERS=customers
MONGO_COLLECTION_FEEDBACK=feedback
MONGO_COLLECTION_ORDERS=orders
```

## 🎯 Usage

### 1. KPI Analytics Mode
```
"What's the total revenue for 2025?"
"Show me top performing products"
"How many active customers do we have?"
```

### 2. CSV Analysis Mode
```
Upload your CSV file, then ask:
"Show the top 10 rows"
"What's the average of column X?"
"Find correlations in the data"
```

### 3. Feedback Analysis Mode
```
"What are the main customer complaints?"
"Show sentiment distribution"
"What's the average rating?"
```

### 4. Advanced Analytics Mode
```
"Cluster customers into 3 segments"
"Build a regression model to predict sales"
"Forecast next quarter revenue"
```

## 📊 Sample Data

The `setup_db.py` script creates:
- **500** sales records with products, regions, revenue
- **200** customer records with segments, lifetime value
- **300** feedback records with ratings and text
- **400** order records with status and amounts

## 🛠️ Development

### Project Inspiration

This project was inspired by learnings from the **VOIS (Vodafone Intelligent Solutions) LMS Platform internship** and extended independently to demonstrate:
- LangChain framework orchestration
- LLM workflow management
- Conversational AI interfaces
- Real-world business intelligence applications

### Key Learning Outcomes
- ✅ LangChain agent architecture
- ✅ OpenAI API integration
- ✅ MongoDB NoSQL operations
- ✅ Streamlit app development
- ✅ Conversational UI/UX design

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- **VOIS Internship** for foundational concepts in conversational AI
- **LangChain** for the powerful agent framework
- **OpenAI** for GPT models
- **Streamlit** for the intuitive UI framework

## 📧 Contact

**Your Name** - [@theharshitamaurya](https://github.com/theharshitamaurya)

Project Link: [https://github.com/theharshitamaurya/Conversational-BI-Analyst](https://github.com/theharshitamaurya/Conversational-BI-Analyst)

---

⭐ **Star this repo if you find it helpful!**

Built with ❤️ using LangChain, OpenAI, Streamlit & MongoDB
