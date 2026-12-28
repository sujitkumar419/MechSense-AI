# MechSense-AI — System Architecture

## 1. Project Overview

MechSense-AI is an Intelligent Industrial AI Platform designed to improve machine monitoring, predictive maintenance, industrial knowledge management, and engineering decision-making.

The platform combines Traditional Machine Learning, Deep Learning, Generative AI, Retrieval-Augmented Generation (RAG), Large Language Models (LLMs), and Agentic AI.

Its objective is not limited to predicting machine failures. It also helps engineers understand machine behavior, investigate abnormalities, retrieve technical knowledge, and make informed maintenance decisions.

## 2. Core System Modules

### 2.1 Smart Machine Monitoring
- Machine registration and management.
- Sensor data ingestion through APIs and CSV uploads.
- Sensor data validation and preprocessing.
- Historical and real-time machine monitoring.
- Machine health status tracking.

### 2.2 AI/ML Intelligence
- Anomaly detection.
- Failure risk prediction.
- Machine health analysis.
- Sensor behavior analysis.
- Model evaluation and performance monitoring.

### 2.3 Industrial Knowledge Hub (RAG)
- Upload machine manuals, technical PDFs, and maintenance documents.
- Document extraction and text chunking.
- Embedding generation.
- Vector database storage and retrieval.
- Context-aware question answering.
- Retrieval from machine-specific documentation and maintenance history.

### 2.4 LLM-powered Industrial Copilot
- Natural language interaction.
- Machine health explanations.
- Sensor anomaly explanations.
- Technical documentation assistance.
- Maintenance report generation.
- Context-aware answers using ML results and retrieved documents.

### 2.5 Agentic AI System
Specialized AI agents will support controlled industrial workflows:

- Monitoring Agent: Reviews machine monitoring information.
- Diagnosis Agent: Analyzes anomalies and prediction results.
- Knowledge Retrieval Agent: Retrieves relevant technical documentation.
- Maintenance Recommendation Agent: Prepares maintenance suggestions.
- Report Generation Agent: Generates structured machine health reports.

Agent workflows will use controlled tools and permissions. Engineers retain approval authority over maintenance actions.

### 2.6 Alerts and Maintenance Management
- Severity-based alerts.
- Alert acknowledgement and closure.
- Maintenance recommendations.
- Maintenance records and service history.
- Engineer review and approval workflow.

### 2.7 Real-time Intelligence
- Live sensor updates.
- WebSocket communication.
- Real-time dashboard updates.
- Instant alert notifications.
- Background task processing.

## 3. Technology Stack

### Frontend
- React
- Next.js
- Tailwind CSS
- Chart visualization libraries
- WebSocket client

### Backend
- Python
- FastAPI
- SQLAlchemy
- Pydantic
- REST APIs
- WebSockets

### Database and Storage
- PostgreSQL
- ChromaDB or FAISS for vector search
- Document storage

### Machine Learning and Deep Learning
- Pandas
- NumPy
- Scikit-learn
- XGBoost
- PyTorch
- Joblib

### Generative AI and RAG
- Large Language Model APIs
- LangChain
- Embedding Models
- Document Processing
- Retrieval-Augmented Generation
- Vector Search

### Agentic AI
- LangGraph
- LLM Tool Calling
- Structured Outputs
- Specialized Agent Workflows

### Real-time and Infrastructure
- Redis
- Celery
- Docker
- Git and GitHub

These technologies will be introduced incrementally according to project requirements.

## 4. High-Level System Architecture

1. Frontend provides the engineering dashboard and user interface.
2. Backend receives requests and validates incoming data.
3. PostgreSQL stores machine information, sensor readings, alerts, and maintenance records.
4. ML services analyze sensor behavior and estimate failure risk.
5. RAG services process technical documents and retrieve relevant information.
6. LLM services generate context-aware explanations and responses.
7. AI agents coordinate authorized monitoring, diagnosis, retrieval, and reporting workflows.
8. Alert services notify engineers about important machine conditions.
9. Frontend displays monitoring results, AI insights, reports, and alerts.

## 5. Data Flow

### Machine Intelligence Flow
1. Machine sensor readings are received.
2. Backend validates incoming data.
3. Valid readings are stored in PostgreSQL.
4. ML models evaluate sensor behavior.
5. Anomaly detection identifies unusual patterns.
6. Failure prediction estimates risk when an applicable model exists.
7. Alert services generate relevant notifications.
8. Engineers review the results.

### RAG and LLM Flow
1. Engineers upload technical documents.
2. Document processing extracts and cleans text.
3. Text is divided into meaningful chunks.
4. Embedding models convert chunks into vector representations.
5. Vectors and metadata are stored in a vector database.
6. User submits a natural language question.
7. Retrieval searches for relevant document sections.
8. Retrieved context is provided to the LLM.
9. LLM generates a context-aware response with supporting document references where available.

### Agentic AI Flow
1. An authorized user initiates a task.
2. An orchestrated agent workflow identifies the required operation.
3. Relevant monitoring, ML, and knowledge retrieval tools are called.
4. Results are combined and analyzed.
5. The system prepares recommendations or reports.
6. Engineer reviews the output before any consequential maintenance action.

## 6. Machine Learning Strategy

- Logistic Regression as a baseline classifier.
- Random Forest and XGBoost as candidate failure prediction models.
- Isolation Forest for unsupervised anomaly detection.
- Statistical median and MAD as baseline anomaly detection methods.
- Precision, Recall, F1-score, PR-AUC, ROC-AUC, and confusion matrix for evaluation.

Anomaly scores and failure probabilities will remain separate outputs.

## 7. Dataset Strategy

Initial model development will use the AI4I 2020 Predictive Maintenance Dataset.

The dataset is synthetic and does not represent live factory sensor data.

Technical manuals, maintenance documents, and sample records will be used to develop and test the RAG pipeline.

Real-world deployment requires validation using relevant industrial data and documentation.

## 8. Safety, Reliability, and Limitations

- An anomaly does not prove machine failure.
- Failure probability is an estimate, not a guarantee.
- LLM responses may be incorrect and must be reviewed.
- RAG responses should use relevant retrieved context and document references where available.
- AI agents must operate within defined permissions.
- The system will not automatically shut down machines.
- Consequential maintenance actions require engineer approval.
- Sensitive machine data and credentials must be protected.
- Model performance must be monitored and validated.

## 9. Development and Integration Strategy

Frontend, backend, ML, RAG, and agent modules will be developed independently and integrated through documented APIs and controlled interfaces.

Development will follow these phases:

1. Foundation: Project structure, database, backend APIs, and frontend dashboard.
2. Machine Intelligence: Data processing, anomaly detection, and failure prediction.
3. GenAI and RAG: Document ingestion, embeddings, vector search, and LLM integration.
4. Agentic AI: Specialized agents, tool calling, and orchestrated workflows.
5. Advanced Platform: Real-time monitoring, maintenance management, testing, and deployment.

## 10. Project Vision

MechSense-AI aims to become an intelligent industrial platform that combines machine data, predictive analytics, technical knowledge, and generative AI to support engineers in understanding and managing machine health.
