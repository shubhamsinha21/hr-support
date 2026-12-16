## Application Functionalities

### Document upload & ingestion

-> upload pdf/text and supported docs directly to S3 using presigned URL's
-> the ingestion worker extracts text, chunks it, generates Embeddings, indexes, Pinecone vectors and track status

### Enterprise RAG chat

-> ask natural language questions
-> langgraph retrieves relevant Pinecone context and uses Bedrock Nova lite to generate document-grounded responses, with source references where available

### Persistent conversation memory

-> store chat messages in PostgresSQL and use recent conversation to understand follow up questions

### Input and output guardrails

-> apply deterministic checks to detect selected prompt-injection patterns,
-> requests for secrets and potentially unsafe generated output.

### Human-in-the-loop (HITL)

-> route sensitive requests such as document deletion or policy modifications to a pending approval queue.
-> Administrators can approve or reject requets in the dashboard.

### Audit trail & feedback

-> record application events and approval decisions in PostgresSQL
-> capture user feedback for review and improvement.

### Observability with Glassflow Rius

-> instrument langgraph nodes, document ingestion, pinecone operations
-> and bedrock calls to inspect execution traces, latency and errors
-> sensitive content capture can be disabled

### Dashboard & usability

-> provide chat, document upload, approvals and metrics views
-> keep chat at a fixed height with scrollable message history and auto-scroll to new messages

## AWS

- In aws you have differennt services like: 
1. s3 service
2. bedrock service
3. ec2 instance
4. database service
5. etc

- i dont need all EC2 services, rather i need only:
1. ec2 instance 
2. bedrock service
3. s3 bucket
4. ecr

- for providing only specofic permissions, we have IAM
- identity access management (used to provide specific permissions to the application)

**POINTS**

1. Logged in render cloud and created a database
2. For the database URL, we dont need to give double quotation "" ""
3. In render, you cannot see tables and database. so you need a 3rd party client (pgadmin)
4. Inside vs code, we will connect database to PgAdmin
5. INSTALLED IN VS CODE **SQLTools PostgreSQL/Cockroach**
6. INSTALLED IN VD CODE **SQLTools**

7. we have connected to our postresSQL via vs code.
8. we can view everything like schema, event triggers, etc on client mode
9.  we are unable to do so over server (render)

10. Logged in to **Rius Glassflow** and created API_KEY and other details. 
11. Added all of them in .env
