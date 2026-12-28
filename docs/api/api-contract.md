# MechSense-AI API Contract

Version: 2.0
Status: Draft
Base URL: http://localhost:8000/api/v1

## 1. General API Guidelines

- All API responses must use JSON.
- All endpoints must use the /api/v1 prefix.
- Use appropriate HTTP status codes.
- Validate request data using Pydantic schemas.
- Protect sensitive endpoints with authentication and authorization.
- Never expose secrets or internal errors in API responses.

## 2. Health and System APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Check backend health |
| GET | /system/status | Check platform component status |

## 3. Machine Management APIs

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /machines | List registered machines |
| POST | /machines | Register a machine |
| GET | /machines/{machine_id} | Retrieve machine details |
| PATCH | /machines/{machine_id} | Update machine details |
| DELETE | /machines/{machine_id} | Deactivate or remove a machine |

## 4. Sensor Monitoring APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /machines/{machine_id}/readings | Submit sensor readings |
| GET | /machines/{machine_id}/readings | Retrieve historical readings |
| GET | /machines/{machine_id}/metrics | Retrieve machine metrics |
| GET | /machines/{machine_id}/health | Retrieve current machine health |

## 5. AI and Machine Learning APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /ai/anomaly-detection/predict | Detect anomalous readings |
| POST | /ai/failure-prediction/predict | Estimate failure risk |
| GET | /ai/models/status | Retrieve model information |
| GET | /ai/machines/{machine_id}/analysis | Retrieve machine AI analysis |

Anomaly scores and failure probabilities represent different outputs and must never be treated as interchangeable.
## 6. Industrial Knowledge Hub APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /knowledge/documents/upload | Upload machine manuals and technical documents |
| GET | /knowledge/documents | List uploaded documents |
| GET | /knowledge/documents/{document_id} | Retrieve document details |
| DELETE | /knowledge/documents/{document_id} | Remove a document |
| POST | /knowledge/search | Search relevant industrial knowledge |
| GET | /knowledge/status | Check knowledge base status |

## 7. RAG and AI Copilot APIs

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /copilot/chat | Ask industrial questions |
| GET | /copilot/conversations | Retrieve conversation history |
| GET | /copilot/conversations/{conversation_id} | Retrieve a conversation |
| POST | /copilot/machine-analysis | Generate machine health explanations |
| POST | /copilot/maintenance-report | Generate maintenance reports |

Copilot responses should use relevant retrieved context wherever applicable. Document references should be included when available.

## 8. Agentic AI Workflows

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /agents/workflows | Start an AI workflow |
| GET | /agents/workflows/{workflow_id} | Retrieve workflow status |
| POST | /agents/workflows/{workflow_id}/approve | Approve a pending action |
| POST | /agents/workflows/{workflow_id}/cancel | Cancel a workflow |

Agent workflows must use controlled tools and permissions. Consequential maintenance actions require authorized engineer approval.

## 9. Alerts and Notifications

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /alerts | List alerts |
| GET | /alerts/{alert_id} | Retrieve alert details |
| PATCH | /alerts/{alert_id} | Acknowledge or update an alert |
| GET | /notifications | Retrieve notifications |
## 10. Maintenance Management

| Method | Endpoint | Purpose |
|---|---|---|
| POST | /maintenance/records | Create maintenance record |
| GET | /maintenance/records | Retrieve maintenance records |
| GET | /maintenance/recommendations | Retrieve recommendations |
| PATCH | /maintenance/records/{record_id} | Update maintenance record |

## 11. Dashboard

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /dashboard/summary | Overall platform summary |
| GET | /dashboard/machine-health | Machine health statistics |
| GET | /dashboard/alerts | Recent alerts |

## 12. Real-time Updates

WebSocket endpoint:

/api/v1/ws/monitoring

Provides authorized live machine readings, health updates, and alert notifications.

## 13. Example Machine Response

{
  "machine_id": "MCH-001",
  "machine_name": "Industrial Motor 01",
  "health_status": "healthy",
  "temperature": 45.6,
  "rotational_speed": 1500,
  "torque": 40.2,
  "failure_probability": 0.08,
  "anomaly_score": null
}

## 14. Health Status Values

- healthy
- warning
- critical
- learning
- unknown

## 15. Development and Reliability Rules

- All API responses must use JSON.
- API versioning must use the /api/v1 prefix.
- Failure probability must be between 0 and 1.
- Missing predictions must be represented as null or an explicit unavailable status, never zero.
- Anomaly scores and failure probabilities must remain separate.
- RAG responses should include document references where available.
- LLM-generated recommendations must be reviewed by authorized engineers.
- Consequential maintenance actions require explicit approval.
- Authentication and authorization must protect sensitive endpoints.
- Frontend and backend developers must coordinate before changing API schemas.
- API contracts must be updated whenever endpoint behavior or response schemas change.

## 16. Important Note

This document defines the planned API contract for MechSense-AI.
Endpoints and response schemas may evolve during development.
Not every endpoint is implemented yet. Implementation status must be verified separately.
