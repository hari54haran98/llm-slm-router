# 🚀 LLM-SLM Router

A smart routing system that reduces LLM API costs by **47%** by sending simple queries to Small Language Models (SLM) and complex queries to Large Language Models (LLM).

## 📊 Performance Summary

| Metric | Value |
|--------|-------|
| **Cost Savings** | **47.1%** |
| SLM Avg Latency | 2,919ms |
| LLM Avg Latency | 29,454ms |
| Success Rate | 100% (30/30 queries) |

## 🏗️ Architecture
User Query
↓
SLM Classifier (Gemma-2B)
↓
┌─────────────────────────────────────────────┐
│ Simple → SLM (Gemma-2B) → fast, cheap │
│ Complex → LLM (Llama 70B) → accurate │
│ Code → LLM (Llama 3.3-70B) │
│ Financial → LLM (Llama 8B) │
└─────────────────────────────────────────────┘
↓
Confidence Scoring → Fallback to LLM if <0.7
↓
Answer + Analytics


## 🛠️ Technology Stack

| Component | Technology |
|-----------|------------|
| SLM | Gemma-2B (NVIDIA NIM) |
| LLM | Llama 3.1-70B, Llama 3.3-70B, Llama 8B |
| API Framework | FastAPI + Uvicorn |
| Analytics | CSV logging + statistics |
| Deployment | Docker / AWS EC2 |

## 📡 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/route` | POST | Route a query to optimal model |
| `/analytics` | GET | Cost savings report |
| `/models` | GET | List available models |
| `/docs` | GET | Auto-generated API documentation |

## 📈 Load Test Results (30 queries)

### Latency

| Model Type | Count | Avg Latency | Min | Max |
|------------|-------|-------------|-----|-----|
| SLM (Gemma-2B) | 10 | 2,919ms | 327ms | 4,499ms |
| LLM (Llama family) | 20 | 29,454ms | 964ms | 128,243ms |

### Cost Analysis

| Scenario | Cost |
|----------|------|
| **With Router (SLM + LLM)** | **$0.00793** |
| Without Router (all LLM) | $0.01500 |
| **Savings** | **$0.00707 (47.1%)** |

## 🚀 Quick Start

### 1. Clone the repository


git clone https://github.com/hari54haran98/llm-slm-router.git
cd llm-slm-router

2. Install dependencies

pip install -r requirements.txt

3. Set up environment variables

Create .env file:
NVIDIA_API_KEY=your-api-key-here

4. Run the API
python api.py

5. Test the router
curl -X POST http://localhost:8000/route \
  -H "Content-Type: application/json" \
  -d '{"question": "What is machine learning?"}'


📊 Analytics Dashboard
Once running, visit:

URL	Information
http://localhost:8000/analytics	Cost savings report
http://localhost:8000/models	Available models
http://localhost:8000/docs	API documentation
🔍 Key Insights
Finding	Implication
SLM is 10x faster for simple queries	Use SLM for high-volume, routine questions
47% cost reduction	Router pays for itself immediately
100% success rate	Production-ready reliability
Automatic fallback	Graceful degradation when uncertain
📁 Project Structure
text
llm-slm-router/
├── api.py                 # FastAPI endpoints
├── router.py              # Core routing logic
├── confidence.py          # Confidence scoring
├── load_test.py           # Performance testing
├── requirements.txt
└── .env.example
🎯 Use Cases
Domain	Simple (→ SLM)	Complex (→ LLM)
Customer Support	FAQs, status checks	Troubleshooting, escalations
Code Assistance	Syntax questions	Debugging, architecture
Finance	Balance inquiries	Investment analysis
RAG Systems	Fact retrieval	Multi-step reasoning
📝 License
MIT

👨‍💻 Author
Hariharan



## Scroll Down and Click "Commit New File"

---

## Then Create `.env.example`

### Click "Add file" → "Create new file"

Name: `.env.example`

Content:
NVIDIA API Key
Get your free key from: https://build.nvidia.com
NVIDIA_API_KEY=your-api-key-here

text

Click "Commit new file"

---

## Then Create `requirements.txt`

Click "Add file" → "Create new file"

Name: `requirements.txt`

Content:
openai>=1.0.0
python-dotenv>=1.0.0
fastapi>=0.104.0
uvicorn>=0.24.0
pandas>=2.0.0
requests>=2.31.0


