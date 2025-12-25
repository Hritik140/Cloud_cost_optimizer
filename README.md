# AI-Powered Cloud Cost Optimizer

An AI-driven cloud cost optimization system that analyzes cloud usage,
generates realistic billing data, detects budget overruns, and produces
intelligent cost-saving recommendations using Large Language Models (LLMs).

---

## 🚀 Features

- Project profile ingestion
- LLM-generated mock cloud billing data
- Cost aggregation and budget variance analysis
- AI-powered optimization recommendations
- JSON-based cost optimization report
- CLI-driven workflow

---

## 🧠 System Architecture

Project Description
↓
Project Profile (JSON)
↓
Billing Generator (LLM)
↓
Cost Analysis Engine
↓
LLM Recommendations
↓
Optimization Report (JSON)



---

## ⚙️ Setup Instructions

### 1️⃣ Clone the Repository
```bash
git clone https://github.com/<your-username>/cloud-cost-optimizer
cd cloud-cost-optimizer


## create virtual environment
python -m venv venv

venv\Scripts\activate

source venv/bin/activate

## Install dependencies
pip install -r requirements.txt

## create .env

HF_API_KEY=your_huggingface_api_key
HF_MODEL=meta-llama/Meta-Llama-3-8B-Instruct

## Run the project
python cost_optimizer.py


## CLI Menu

1. Enter new project description
2. Run Complete Cost Analysis
3. View Recommendations
4. Export Report
5. Exit



📊 Output Files are saved automatically in the data/ directory:

project_profile.json

mock_billing.json

cost_optimization_report.json



🧩 Technology Stack

1. Python 

2. Hugging Face Router API

3 Meta LLaMA 3 (8B)

4. JSON-based data pipelines

5. CLI-based interface