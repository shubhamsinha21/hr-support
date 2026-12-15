## Enterprise AI Project

### 1. Project Goal

- Build an enterprise ready AI knowledge copilot that allows employess to ask natural language questions about organizational documents and receive grounded, contextual answers
- The system combines document ingestion, RAG, persistent conversation memory, safety controls, human approval for sensitive requests and execution observability

### 2. Problem Statement

- Organizational statements are scattered across policies, handbooks, procedures and internal docs
- Employees waste time searching for answers, responses can be inconsistent and ordinary chatbots may hallucinate
- lack acces to current docs or provode insufficient controls for sensitive operations
- Teams also need visibility into failures, response latency and the steps taken by AI workflows

### 3. Proposed Solution

- This enterprise AI provides a single chat interface over approved enterprise docs
- Files are uploaded to Amazon S3, processed into searchable chunks, embedded with Amazon Bedrock Titan and indexed in Pinecone
- A langgraph workflow retries relevant context, uses Amazon Nova lite to compose an answer and applies quardrails
- PostgressSQL stores chat history and application records, and potentially sensitive actions enter a human-in-the-loop (HITL) approval queue.
- GlassFlow Rius provides observability for operations.

### 4. Real-World Use Cases

- **HR and employee policies**: ask about leave policies, working hours, remote work and onboarding rules
- **IT and security knowledge**: find passwords, MFA, device security and incident-reporting procedures
- **Operations and travel policies**: Retrieve reimbursement rules, approval chains, and internal process guidance
- **Multi-turn knowldge assistance**: ask follow-up questions without repeating the original context
- **Controlled administrative policies**: route doc deletion or policy modification requests for human review before any separately implemented execution

### 5. Technology Stack

| Technology | Purpose |
|---|---|
| **Python + FastAPI** | Backend APIs for chat, file uploads, ingestion triggers, approvals, and metrics. |
| **HTML + CSS + JavaScript** | Browser dashboard with chat, document uploads, approvals, and scrollable conversation history. |
| **LangGraph** | Orchestrates retrieval, memory, guardrails, model calls, and Human-in-the-Loop (HITL) routing. |
| **Amazon S3** | Stores documents; browser uploads are handled through pre-signed URLs. |
| **Amazon Bedrock Titan Embeddings V2** | Converts document chunks and queries into semantic vectors (1024 dimensions). |
| **Amazon Bedrock Nova Lite** | Generates responses using retrieved enterprise context. |
| **Pinecone** | Stores embeddings and retrieves semantically similar document chunks. |
| **Render PostgreSQL** | Persists document metadata, conversations, approvals, feedback, and audit events. |
| **GlassFlow Rius** | Traces agent, ingestion, model, and retrieval operations. |
| **Deterministic Python Guardrails** | Screens selected input/output patterns; not a substitute for comprehensive security controls. |
| **Ingestion Worker (`worker/ingest.py`)** | Extracts text, chunks documents, generates embeddings, and updates indexes and processing statuses. |

### 6. System Architecture

![System architecture design](images/System-architecture.png)

#### How the Architecture works

**Ingestion**:
- A user uploads a document to S3.
- the ingestion worker extracts and chunks text, requests Titan embeddings
- stores vectors in Pinecone, and updates doc metadata/status in PostgreSQL

**Chat**:
- a user question reaches fastapi and langgraph.
- the workflow consults conversation history, retrieves relevant Pinecone chunks
- invokes Nova lite, applies guardrails and returns a grounded response,
- sensitive req can create HITL approval records instead of immediately performing the requested action

**Observability**:
- GlassFlow Rius receives traces from explicit operations.
- tracing should avoid exporting sensitive docs or prompt content by default

### 7. Workflow Architecture

![Workflow architecture design](images/Workflow-architecture.png)


### 8. Deloyment Architecture

![Deployment architecture design](images/Deployment-architecture.png)





