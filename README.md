# Ecommerce Assistant: LLM-Powered Customer Service System

A modular **LLM-powered ecommerce customer service assistant** that combines **tool-calling agents**, **FAISS-based Retrieval-Augmented Generation (RAG)**, and **session-aware conversational memory** to handle real-world ecommerce workflows such as order tracking, returns, product inquiries, and policy Q&A.  
The system is exposed via a **FastAPI backend** and paired with a lightweight **web UI**, designed for extensibility, correctness, and deployment readiness.

---

## Key Features

- **Multi-turn conversational assistant** with session isolation  
- **Agentic tool-calling** for structured ecommerce actions  
- **FAISS semantic retrieval** for FAQ & policy knowledge  
- **Grounded responses** with explicit tool or KB usage  
- **“I don’t know” fallback** when information is missing  
- **FastAPI service layer** for UI, CLI, and API clients  
- **Clean, modular architecture** following separation of concerns  
- **Docker & CI/CD ready**

---

## Supported Capabilities

### 🛒 Ecommerce Operations
- Order status lookup
- Return creation and return status tracking
- Product information retrieval
- Coupon and stock visibility
- Human handoff / ticket creation

### 📚 Knowledge Base (RAG)
- Semantic search over internal documents (FAISS)
- Top-k retrieval with similarity scores
- LLM answers grounded in retrieved context
- Hallucination avoidance via strict prompting

### 💬 Conversation & Memory
- Session-based multi-turn conversation
- Context persisted per `session_id`
- UI-driven or API-driven chat flows
- Explicit control over when tools are invoked

---

## 📸 Demo: How the Ecommerce Assistant Works

Below is a step-by-step demonstration of a realistic user interaction.

### Order Inquiry & Context Preservation

<p align="center">
  <img src="images/ecommerce_chatbot_1.png" width="85%" />
</p>

**What’s happening:**

- The user asks to check their order status.
- The assistant detects missing required information (order ID) and asks a follow-up question.
- Once the order ID is provided, the assistant:
  - Retrieves the order status
  - Returns delivery confirmation
  - Provides tracking information
- The conversation retains session context, allowing the user to continue seamlessly without restarting.

**Demonstrates:**
- Intent classification (`order_status`)
- Slot filling (order ID)
- Session-based memory
- Tool-grounded responses (no hallucinated order data)

---

### Return Workflow & Human Escalation

<p align="center">
  <img src="images/ecommerce_chatbot_2.png" width="85%" />
</p>

**What’s happening:**

- The user initiates a return request.
- The assistant:
  - Requests the return reason
  - Creates a return request (RMA) once sufficient information is provided
  - Confirms next steps and refund conditions
- When the user asks for a human agent, the assistant:
  - Escalates the case
  - Creates a support ticket
  - Confirms handoff to a human representative

**Demonstrates:**
- Multi-step workflow handling
- Business rule enforcement (return reason required)
- Automated ticket creation
- Human-in-the-loop escalation

---

### Policy-Aware Return Handling

The Ecommerce Assistant enforces cancellation and return rules strictly based on the **retrieved return policy**.  
If a user’s request **does not meet policy requirements**, the system will **explicitly reference the policy and explain why the request cannot proceed**, instead of approving it blindly.

**What’s happening:**

- The assistant **checks the order status first** (e.g., processing, shipped, delivered).
- If cancellation is no longer allowed, the assistant **cites the policy** and redirects the user to the return flow.
- During the return process, the assistant **validates the return reason**.
- If the provided reason is invalid or unrelated, the assistant:
  - rejects the request,
  - explains the policy requirement,
  - prompts the user to provide a valid reason (e.g., *damaged*, *wrong size*, *not needed*).

This ensures all actions are **policy-compliant, transparent, and explainable**.

| Cancellation & Return Flow | Policy Enforcement on Invalid Reason |
|---|---|
| <img src="images/ecommerce_3.png" width="85%" /> | <img src="images/ecommerce_4.png" width="85%" />

---

**Demonstrates:**
- Prevents invalid or non-compliant return requests  
- Avoids hallucinated approvals or denials  
- Clearly communicates **why** a request is rejected  
- Aligns LLM behavior with real-world business rules  

This demonstrates **policy-grounded decision-making**, which is critical for production-grade customer support systems.
## Architecture Overview

```text
User (UI / CLI / API)
        ↓
FastAPI /chat Endpoint
        ↓
CustomerServiceAgent (Agentic LLM)
        ↓
Tool Selection (if needed)
   ├── Order / Return / Product Tools
   ├── FAISS Knowledge Base Search
   └── Human Handoff
        ↓
LLM Response Synthesis
        ↓
Grounded Answer + Structured Output
```

## Agent Modes

### Tool-Calling Agent (Primary)
- Dynamically decides when to call tools
- Uses structured outputs for reliability
- Prevents fabricated order or policy data

### RAG Knowledge Agent
- FAISS retrieval → context grounding → answer generation
- Responds **“I don’t know”** when no relevant knowledge exists
- Designed for FAQ, policies, and documentation

---

## Project Structure

```text
ecommerce_assistant/
├── core/                 # Configuration & logging
├── infra/                # FAISS store, file store, DB adapters
├── services/             # Agent logic, memory, repositories
│   ├── agent.py          # Tool-calling LLM agent
│   ├── memory_store.py   # Session-based memory
│   ├── repositories.py  # Order / Return / Product repos
│   └── toolspecs.py      # Tool schemas for the agent
├── tools/                # Business logic tools
│   ├── orders.py
│   ├── returns.py
│   ├── products.py
│   ├── kb_faiss.py
│   └── handoff.py
├── data/
│   ├── docs/             # Knowledge base documents
│   └── memory.json       # Conversation memory
├── ui.html               # Web UI
├── main.py               # FastAPI entry
├── cli.py                # CLI interface
├── Dockerfile
├── docker-compose.yml
└── README.md
```
## Getting Started

### 1. Environment Setup
Create a `.env` file:

```env
OPENAI_API_KEY=your_api_key_here
LLM_MODEL=gpt-4o-mini
DOCS_PATH=data/docs
MEMORY_PATH=data/memory.json
```

## 2. Build the Knowledge Base (FAISS)

```bash
python -m tools.kb_faiss
```

This step:
- Loads documents from `data/docs`
- Generates embeddings
- Builds and stores a FAISS index

## 3. Run the Application

```bash
uvicorn main:app --reload --port 8000
```

Backend available at:

```text
http://127.0.0.1:8000
```

Health check:

```bash
GET /health
```

---

# API Usage

## Chat Endpoint

```bash
POST /chat
```

### Request Example

```json
{
  "message": "Check my order status",
  "session_id": "sess_123"
}
```

### Response Includes

- Assistant reply
- Tool-grounded result (if used)
- Session-aware context handling

# Design Choices

- FAISS for efficient local vector search
- Agent-first design to avoid brittle keyword routing
- Explicit repositories to avoid hidden state
- Session isolation to prevent context leakage
- Tool-grounded responses to eliminate hallucination
- Config-driven architecture for easy extension

---

# Why Agentic RAG for Ecommerce?

Traditional chatbots struggle with:

- Hallucinated order data
- Inconsistent state
- Poor multi-turn reasoning

This system combines deterministic tools with LLM reasoning, enabling:

- Reliable order & return handling
- Policy-accurate answers
- Natural conversational UX
- Enterprise-ready extensibility

---

## Author

**Yanzhi (Jerry) Cui**  
Applied Mathematics, UC Berkeley

