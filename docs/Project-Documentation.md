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

```

**Tech**                    **Purpose**

Python + fastapi ->  backend API's for chat uploads, ingestion triggers, approvals and metrics

Html + css + js ->  Browser dashboard with chat, upload, approvals and scrollable history

Langgraph ->  orchaestrates retrieva, memory, guardrails, model calls and HITL routing

```