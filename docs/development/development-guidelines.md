# MechSense-AI Development Guidelines

## 1. Project Development Principles

- Build MechSense-AI as an Intelligent Industrial AI Platform.
- Follow modular, scalable and maintainable architecture.
- Keep backend, frontend, ML and GenAI modules separated.
- Prefer readable, reusable and testable code.
- Do not assume a planned feature is already implemented.
- Update documentation when architecture or implementation changes.

## 2. Git Workflow

- main is the stable branch.
- Never develop directly on main.
- Use separate feature branches.
- Submit Pull Requests before merging changes.
- Review code before merging.
- Keep commits focused and descriptive.

## 3. Branch Naming

- feature/backend
- feature/frontend
- feature/ml
- feature/rag
- feature/agents
- fix/issue-description
- docs/documentation-update

## 4. Code Organization

- Keep backend, frontend and ML code in their respective directories.
- Use meaningful filenames, functions and class names.
- Avoid unnecessary duplicate code.
- Keep modules focused on a single responsibility.
- Separate API routes, schemas, services and database models.
- Keep configuration outside application logic.
## 5. Backend Guidelines

- Use FastAPI for REST APIs.
- Use Pydantic for request and response validation.
- Version APIs under /api/v1.
- Keep business logic inside service modules.
- Use SQLAlchemy for database operations.
- Keep database models and API schemas separate.
- Handle exceptions using appropriate HTTP status codes.
- Never hardcode credentials or production URLs.
- Document API changes in docs/api/api-contract.md.

## 6. Database Guidelines

- Use PostgreSQL for structured application data.
- Design relationships and constraints carefully.
- Use database migrations for schema changes.
- Avoid storing unnecessary duplicate information.
- Validate data before database insertion.
- Never commit real database credentials.

## 7. Machine Learning Guidelines

- Separate training, evaluation and inference code.
- Prevent data leakage during preprocessing.
- Use suitable classification and anomaly detection metrics.
- Save preprocessing and model artifacts together.
- Document model versions and feature order.
- Keep anomaly scores separate from failure probabilities.
- Treat failure probability as an estimate, not a guarantee.
- Validate model inputs and handle missing values.
- Document dataset sources and limitations.
- Never claim synthetic dataset results represent real factory performance.
## 8. GenAI and RAG Guidelines

- Keep document ingestion, chunking, embedding and retrieval modules separate.
- Store document metadata and source references.
- Use suitable vector database technology such as ChromaDB or FAISS.
- Retrieve relevant context before generating knowledge-based answers.
- Avoid presenting unsupported information as verified facts.
- Handle document processing errors and unsupported formats.
- Respect document access permissions.

## 9. LLM and Industrial Copilot Guidelines

- Keep LLM integration inside dedicated service modules.
- Store API keys in environment variables.
- Validate user inputs and model outputs.
- Handle API failures, rate limits and timeouts.
- Include retrieved document references wherever available.
- Clearly communicate uncertainty and limitations.
- Do not treat LLM-generated maintenance advice as guaranteed.

## 10. Agentic AI Guidelines

- Use LangGraph or an appropriate orchestration framework.
- Keep agents focused on specific responsibilities.
- Define permitted tools and actions for each agent.
- Validate tool inputs and outputs.
- Maintain workflow status and execution logs.
- Require authorized engineer approval for consequential maintenance actions.
- Never allow agents to independently execute machine shutdown or other consequential physical actions.

## 11. Real-time Monitoring Guidelines

- Use WebSockets for authorized live updates.
- Validate incoming sensor data.
- Handle connection failures and reconnections.
- Avoid unnecessary database and network operations.
- Keep real-time processing separate from background tasks.
## 12. Frontend Guidelines

- Use Next.js and React with reusable components.
- Use Tailwind CSS for consistent styling.
- Keep API communication inside service modules.
- Follow the shared API contract.
- Handle loading, empty, success and error states.
- Use responsive layouts.
- Keep environment-specific URLs in environment variables.
- Implement dashboard, machine monitoring, alerts, reports and AI Copilot interfaces.
- Display AI-generated results with suitable context and limitations.

## 13. Security Guidelines

- Never commit API keys, passwords or database credentials.
- Use environment variables for secrets.
- Keep .env files out of Git.
- Validate and sanitize incoming data.
- Apply authentication and role-based authorization.
- Protect document access and sensitive machine information.
- Avoid exposing internal errors or sensitive logs.

## 14. Testing and Quality Assurance

- Write unit tests for important modules.
- Test API endpoints independently.
- Validate ML preprocessing and inference pipelines.
- Test document ingestion and retrieval.
- Test LLM and agent failure scenarios.
- Verify frontend and backend integration.
- Run tests before merging changes.

## 15. Collaboration and Integration

- Backend and frontend developers must coordinate API schemas.
- Share endpoint specifications before frontend integration.
- Use feature branches and Pull Requests.
- Test modules independently.
- Review integration changes.
- Communicate breaking changes early.
- Update documentation whenever contracts or architecture change.

## 16. Deployment and Configuration

- Use Docker for consistent development and deployment environments.
- Maintain separate development and production configurations.
- Never expose secrets in source code or logs.
- Configure database, vector storage and external services securely.
- Verify application health after deployment.
- Document deployment steps and known limitations.

## 17. Final Development Principle

MechSense-AI must be developed as a reliable, explainable and maintainable Intelligent Industrial AI Platform.

Accuracy, security, traceability, human approval and clear documentation take priority over unnecessary complexity.
