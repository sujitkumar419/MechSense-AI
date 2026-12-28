# MechSense-AI

### Intelligent Industrial AI Platform

**Predict. Prevent. Understand. Improve.**

MechSense-AI is an AI-powered industrial intelligence platform designed to monitor machine health, detect abnormal behavior, estimate failure risks, manage industrial knowledge and assist maintenance teams through Generative AI and controlled AI-agent workflows.

The platform combines Machine Learning, Deep Learning, Retrieval-Augmented Generation (RAG), Large Language Models and real-time monitoring into one integrated system.

## Vision

To build an intelligent industrial platform that helps maintenance teams understand machine conditions, access technical knowledge, investigate potential problems and make better-informed maintenance decisions.

## Core Capabilities

### 1. Smart Machine Monitoring
- Machine registration and management.
- Sensor data ingestion through APIs and CSV files.
- Historical machine readings.
- Real-time machine health monitoring.

### 2. AI and Machine Learning Intelligence
- Machine anomaly detection.
- Failure risk prediction.
- Machine health analysis.
- Intelligent alerts and risk insights.

### 3. Industrial Knowledge Hub
- Upload machine manuals and technical documents.
- Document processing and text chunking.
- Embedding generation and vector search.
- Retrieval of relevant maintenance knowledge.

### 4. LLM-Powered Industrial Copilot
- Ask questions about machine conditions.
- Understand sensor anomalies.
- Retrieve relevant technical knowledge.
- Generate maintenance summaries and reports.
- Provide context-aware responses with document references where available.

### 5. Agentic AI System
- Specialized AI agents for monitoring and diagnosis.
- Knowledge retrieval and maintenance recommendation workflows.
- Report generation.
- Controlled tool execution and engineer approval.

### 6. Alerts and Maintenance Management
- Severity-based machine alerts.
- Alert acknowledgement and tracking.
- Maintenance history and records.
- AI-assisted maintenance recommendations.

### 7. Real-time Intelligence
- Live machine monitoring.
- WebSocket-based updates.
- Real-time health and alert notifications.
## Technology Stack

| Layer | Planned Technologies |
|---|---|
| Frontend | Next.js, React, Tailwind CSS |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, SQLAlchemy |
| Machine Learning | Pandas, NumPy, Scikit-learn, XGBoost |
| Deep Learning | PyTorch |
| GenAI and RAG | LLM APIs, LangChain, Embeddings |
| Vector Database | ChromaDB or FAISS |
| Agentic AI | LangGraph, Tool Calling |
| Real-time | WebSockets, Redis |
| Background Tasks | Celery |
| Infrastructure | Docker, Git, GitHub |

*These are planned technologies. Their implementation and integration will happen progressively.*

## Project Structure

- `backend/` - FastAPI application, APIs, services and database integration.
- `frontend/` - Next.js dashboard and user interface.
- `ml/` - Data processing, model training and inference.
- `docs/` - Architecture, API contracts and development guidelines.

## Development Approach

The project will be developed in progressive phases:

1. Foundation: Project structure, database, APIs and frontend dashboard.
2. Machine Intelligence: Anomaly detection and failure risk prediction.
3. GenAI and RAG: Document ingestion, embeddings and knowledge retrieval.
4. Agentic AI: Specialized agents and controlled workflows.
5. Advanced Platform: Real-time monitoring, maintenance management, testing and deployment.

## Project Status

**Status:** Under Development

MechSense-AI is under active development. Features described in this README represent the intended platform capabilities; not all features are implemented yet.

## Safety and Reliability

- Failure predictions are estimates, not guarantees.
- Anomaly scores and failure probabilities are separate metrics.
- Initial ML development uses the synthetic AI4I 2020 Predictive Maintenance Dataset.
- Synthetic dataset performance does not establish real-world factory performance.
- RAG and LLM responses may contain errors and require human review.
- Consequential maintenance actions require authorized engineer approval.
- The platform is designed for decision support, not autonomous machine control.

## Documentation

- [System Architecture](docs/architecture/system-architecture.md)
- [API Contract](docs/api/api-contract.md)
- [Development Guidelines](docs/development/development-guidelines.md)

## Contributors

- Sujit Kumar - Backend, AI/ML, GenAI and System Architecture
- Frontend Contributor - Frontend Development

---

**MechSense-AI | Predict. Prevent. Understand. Improve.**

