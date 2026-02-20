# 🌸 Yui AI Chatbot

A personalized AI assistant built with a flexible monorepo architecture, supporting both a fully dockerized Web UI and a lightweight quick-test environment tailored for developers.

## ✨ Key Features

* **Dual-Process Cognitive Architecture:** Engineered based on the "Thinking, Fast and Slow" paradigm to optimize latency and reasoning capabilities:
    * **System 1 (Fast Thinking):** Powered by a local, fine-tuned **LLaMA 3 8B** model (4-bit quantized `Q4_K_M` for edge deployment). It handles rapid, everyday conversational interactions with minimal latency and zero API cost.
    * **System 2 (Slow Thinking):** Integrated with the **Gemini 2.5 Flash API** to dynamically take over complex reasoning, deep analysis, and heavy computational logic when System 1 reaches its limits.
* **Human-like Memory Management:** Features a sophisticated context-retention engine that mimics human cognition:
    * **Short-term & Long-term Memory:** Seamlessly tracks immediate conversational context while persistently storing core facts and user preferences for future interactions.
    * **Memory Decay Algorithm:** Automatically phases out outdated, trivial, or irrelevant information over time, optimizing token usage and preventing context pollution.
* **Advanced Knowledge Integration:** * **RAG (Retrieval-Augmented Generation):** Dynamically fetches external, real-time data to ground the AI's responses and reduce hallucinations.
    * **CAG (Cache-Augmented Generation):** Caches processing results for frequently asked queries to significantly reduce response times and API calls.
* **Monorepo & Dockerized Environment:** Integrates both Frontend and Backend, ready to deploy effortlessly via `docker-compose`.
* **Dual User Interfaces:** Offers both a Full-stack Web App for end-users and a Developer Quick-test environment via `Chainlit`.

* **Monorepo Architecture:** Seamlessly integrates both Frontend and Backend within a single repository for streamlined development and version control.
* **Dockerized Environment:** Ready to deploy via `docker-compose`, effectively eliminating the "works on my machine" syndrome and environment conflicts.
* **Dual User Interfaces:**
    * **Full-stack Web App:** A custom-built frontend delivering a complete end-user experience.
    * **Developer Quick-test (`app.py`):** Integrates `Chainlit` to allow developers to rapidly test and debug the core AI logic flow without the overhead of spinning up the entire frontend architecture.
* **Security-First:** Securely manages sensitive credentials (e.g., `GOOGLE_API_KEY`) through isolated environment variables.

## 📂 Project Structure

```text
Yui-Chatbot/
├── backend/                # Backend source code (AI logic, APIs, Models)
├── frontend/               # Frontend source code (Web App UI)
├── data/                   # Data processing directory (Git ignored)
├── app.py                  # Chainlit entry point for quick testing
├── docker-compose.yml      # Orchestration file for full-stack deployment
├── Dockerfile.backend      # Docker image configuration for the backend
├── requirements.txt        # Python dependencies
└── .env                    # (Git ignored) Environment variables and API keys

```

## 🚀 Getting Started

### Prerequisites
* [Docker](https://www.docker.com/) and Docker Compose (required for Full-stack deployment).
* [Python 3.x](https://www.python.org/) (required for Chainlit quick testing)
### Step 1: Environment Setup
Create a `.env` file in the root directory and configure your API keys (e.g., Google API):
```env
GOOGLE_API_KEY=your_api_key_here
```
### Step 2: Choose Your Deployment Method
* 👉 Option 1: Full-stack Deployment via Docker (Recommended)
This will automatically build and link both the Frontend and Backend services. Open your terminal at the root directory and run:
```env
docker-compose up -d --build
```
The system will pull the necessary dependencies, build the images, and spin up the containers automatically.
* 👉 Option 2: Quick-test via Chainlit (For Developers)
If you want to rapidly test the AI's logic and responses without running the frontend web app, use the `app.py` entry point:
  1. Install the required Python dependencies:
     ```env
     pip install -r requirements.txt
     ```
  2. Launch the Chainlit UI:
     ```env
     chainlit run app.py -w
      ```
Your default browser will automatically open the Chainlit interface, allowing you to interact with Yui immediately.
     
     
     
     
