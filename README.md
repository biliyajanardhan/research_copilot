# 🧠 Research Copilot – Agentic AI Paper Fetcher & LLMOps Platform

Research Copilot is an **Agentic AI & LLMOps-enabled web application** that fetches, analyzes, and summarizes research papers using **Retrieval-Augmented Generation (RAG)**.  
It combines a multi-agent research workflow and real-time Server-Sent Events (SSE) UI with **production LLMOps security guardrails, citation-grounded synthesis, faithfulness verification, and automated MLflow evaluation quality gates**.

---

## 🚀 Features

- 🔍 Search and fetch academic research papers
- 📄 Save and manage paper URLs
- 🧠 Agent-based architecture (`MasterAgent`, `ResearchAgent`, `RAG Agent`, `LLM Answer Agent`)
- 📚 Hybrid RAG pipeline with vector search & strict citation grounding (`[DOC-xxx]`)
- 🛡️ **LLMOps Security & PII Guardrails** (blocks prompt-injection attacks and redacts emails/phone numbers)
- 📊 **Automated MLflow LLMOps Evaluation** (tracks Retrieval Hit Rate, Faithfulness Score, Guardrail Block Rate & Latency)
- ⚡ Real-time streaming responses (SSE) + FastAPI Swagger inference API
- 🌐 Web UI using FastAPI + Jinja2
- 🐳 Containerized with Docker & automated CI/CD via GitHub Actions
- ☁️ Azure-ready architecture (Azure OpenAI, Azure AI Search, Azure Blob Storage)

---

## 🏗️ Project Architecture

### System Architecture
![System Architecture](img/img.png)

> High-level architecture showing the agentic design, FastAPI backend, and Azure service integrations.

---

### Flow Diagram
![Flow Diagram](img/flow_diagram.png)

> End-to-end flow of a user query through the MasterAgent, sub-agents, RAG pipeline, and streaming response (SSE).

---

### LLMOps Guardrails & Evaluation Pipeline
```mermaid
flowchart LR
    subgraph Guard["1. Security & PII Guardrails"]
        USER["User Query"] --> SAN["Prompt-Injection & PII Sanitizer"]
        SAN -->|Policy Violation| BLOCK["HTTP 400 Blocked"]
    end

    subgraph RAG["2. Grounded RAG & Verification"]
        SAN -->|Clean Query| RET["Retriever Agent"]
        RET --> SYN["Citation Synthesis Agent"]
        SYN --> VER["Faithfulness Verifier (>= 0.75)"]
    end

    subgraph Ops["3. Serving & MLflow Quality Gate"]
        VER --> FAST["FastAPI Inference API (:7860)"]
        FAST --> EVAL["MLflow LLMOps Eval Pipeline"]
        EVAL --> GHA["GitHub Actions CI/CD"]
    end
