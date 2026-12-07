# FinnacleDesk – AI-Powered Finance Help Desk

**An intelligent expense claims assistant with RAG, agentic workflows, and automated compliance checks.**

Built as part of a 3-day intensive course on AI-powered software development, FinnacleDesk demonstrates production-oriented patterns for LLM-based systems: retrieval-augmented generation (RAG), tool-calling agents, guardrails, security boundaries, and continuous evaluation.

---

## Table of Contents

- [Overview](#overview)
- [System Architecture](#system-architecture)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Module Breakdown](#module-breakdown)
- [Security & Compliance](#security--compliance)
- [Testing & Evaluation](#testing--evaluation)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Key Learnings](#key-learnings)
- [Roadmap](#roadmap)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgments](#acknowledgments)

---

## Overview

FinnacleDesk helps employees submit expense claims and get instant answers about company finance policies.

The system:

- **Answers policy questions** using RAG over a finance handbook.
- **Processes receipt images** using OCR and Gemini's vision capabilities.
- **Automatically approves or refuses claims** based on configurable business rules.
- **Protects employee privacy** through cross-employee guards and employee-scoped data access.
- **Routes complex cases to managers** through cryptographically signed approval links.
- **Runs automated evaluations** on GitHub pushes to detect regressions.

The project was built module-by-module over six modules, each introducing an additional capability.

---

## System Architecture

### High-Level Architecture

```mermaid
graph TB
    User["Employee"] -->|HTTP| UI["Web UI"]
    UI -->|POST /api/chat| Server["FastAPI Server"]

    Server --> Handler["Request Handler"]

    Handler -->|RAG| Search["Handbook Search"]
    Search -->|Vector Search| ChromaDB[("ChromaDB")]

    Handler -->|Agent Workflow| Agent["LangGraph Agent"]
    Agent --> MCP["MCP Runtime"]
    MCP -->|stdio| Tools["Claims MCP Server"]

    Agent --> Receipt["Receipt Reader"]
    Receipt --> Rules["Decision Engine"]
    Rules --> RuleCard[("rule_card.csv")]
    Rules --> ClaimsDB[("claims.db")]

    Handler --> Guard["Cross-Employee Guard"]
    Guard -.->|Blocks unauthorized queries| Handler

    Agent --> Gemini["Google Gemini API"]

    Manager["Manager"] --> Approval["Approval Pages"]
    Approval --> Links["Signed Links"]
    Links -->|Atomic UPDATE| ClaimsDB

    CI["GitHub Actions"] --> Evals["Evaluation Suite"]
    Evals -->|Replay Mode| Handler

    style Gemini fill:#e1f5ff
    style ChromaDB fill:#fff4e6
    style ClaimsDB fill:#fff4e6
    style RuleCard fill:#fff4e6
    style Guard fill:#ffe6e6
    style Links fill:#ffe6e6
    style CI fill:#e6ffe6
```

### Request Flow: Employee Asks a Question

```mermaid
sequenceDiagram
    participant User as Employee
    participant UI as Web UI
    participant Handler as handler.py
    participant Guard as guard.py
    participant Search as handbook_search.py
    participant DB as ChromaDB
    participant Agent as agent.py
    participant Gemini as Gemini API

    User->>UI: What is my meal limit?
    UI->>Handler: POST /api/chat
    Handler->>Guard: Check cross-employee references
    Guard-->>Handler: Request passes guard

    Handler->>Search: Search meal limit
    Search->>Search: Embed query
    Search->>DB: Similarity search
    DB-->>Search: Top 3 passages
    Search-->>Handler: Passages with FIN-001

    Handler->>Agent: answer(question, passages, asker)
    Agent->>Gemini: Generate grounded answer
    Gemini-->>Agent: Meal limit is ₹2,500 (FIN-001)

    Agent->>Agent: Validate cited sources
    Agent-->>Handler: Answer and citations

    Handler->>Handler: Filter unsupported rule IDs
    Handler-->>UI: Reply, citations, token usage
    UI-->>User: Display answer with sources
```

**Key design decisions:**
- Privacy checks execute before the AI request.
- Retrieval supplies relevant handbook passages.
- Answers are checked against retrieved rule IDs.
- Unsupported rule references are removed before display.

### Request Flow: Employee Submits a Receipt

```mermaid
sequenceDiagram
    participant User as Employee
    participant UI as Web UI
    participant Handler as handler.py
    participant Agent as agent.py
    participant Receipt as receipt_reader.py
    participant Gemini as Gemini Vision
    participant Rules as claim_decision.py
    participant DB as claims.db

    User->>UI: Upload receipt image
    UI->>Handler: POST /api/chat
    Handler->>Agent: Process receipt

    Agent->>Receipt: read_receipt(image)
    Receipt->>Gemini: Extract receipt information
    Gemini-->>Receipt: Amount, vendor, date, category

    Receipt->>Receipt: Inspect extracted text for suspicious instructions
    Receipt-->>Agent: Receipt data and flags

    Agent->>Rules: decide_claim(receipt, employee)
    Rules->>DB: Check duplicate claims
    DB-->>Rules: Duplicate check result

    Rules->>Rules: Evaluate business rules
    Rules-->>Agent: Approval, refusal, or manager review

    Agent->>DB: Save claim
    Agent-->>Handler: Decision and claim ID
    Handler-->>UI: Display claim result
    UI-->>User: Show decision
```

**Key design decisions:**
- Gemini extracts information; it does not decide whether a claim should be approved.
- Business rules execute through deterministic Python logic.
- Suspicious receipt instructions trigger additional review.
- Unclear cases are routed to a manager.

### Request Flow: Manager Approval Link

```mermaid
sequenceDiagram
    participant System as FinnacleDesk
    participant DB as claims.db
    participant Approval as approvals.py
    participant Links as links.py
    participant Manager as Manager
    participant Browser as Browser

    System->>DB: Insert claim (manager_review)
    System->>Approval: request_approval(claim)

    Approval->>Links: make_token(claim_id, approve, expiry, key)
    Links->>Links: Sign payload using HMAC-SHA256
    Links-->>Approval: Approval token

    Approval->>Links: Generate rejection token
    Links-->>Approval: Rejection token

    Approval-->>System: Approval and rejection links
    System->>Manager: Send approval email

    Manager->>Browser: Click approval link
    Browser->>Approval: GET /approve?t=token

    Approval->>Links: check_token(token, key, now)
    Links->>Links: Verify signature and expiry
    Links-->>Approval: Token validation result

    Approval->>DB: BEGIN TRANSACTION
    Approval->>Links: record_decision(claim_id, approved)

    Links->>DB: Guarded UPDATE
    DB-->>Links: Row count = 1

    Links-->>Approval: First decision accepted
    Approval->>DB: Update approval request
    Approval->>DB: COMMIT

    Approval-->>Browser: Decision recorded
    Browser-->>Manager: Success page
```

**Key design decisions:**
- Approval tokens use HMAC-SHA256.
- Signatures are compared using `hmac.compare_digest`.
- Links expire after 48 hours.
- A guarded database update ensures that only the first valid decision changes the claim status.

### Agent Architecture (LangGraph)

```mermaid
graph TB
    Start([Agent Entry]) --> Model["Model Step"]
    Model --> Check{"AI call limit reached?"}

    Check -->|Yes| Stop([Return Result])
    Check -->|No| Tool{"Tool requested?"}

    Tool -->|No| Stop
    Tool -->|Yes| ToolStep["Tool Execution"]

    ToolStep --> Claims["get_my_expense_claims"]
    Claims --> MCP["MCP Server"]
    MCP --> DB[("Claims Database")]
    DB --> MCP
    MCP --> ToolStep

    ToolStep --> Receipt["decide_claim_from_receipt"]
    Receipt --> Vision["Receipt Reader"]
    Vision --> Gemini["Gemini Vision"]
    Gemini --> Vision
    Vision --> Rules["Decision Engine"]
    Rules --> DB
    Rules --> ToolStep

    ToolStep --> Model

    style Model fill:#e1f5ff
    style ToolStep fill:#fff4e6
    style Check fill:#ffe6e6
    style Tool fill:#ffe6e6
    style Stop fill:#e6ffe6
```

**Agent constraints:**
- Maximum of four AI calls per request.
- Tool execution is synchronous.
- Employee identity is passed through system metadata.
- Tools enforce employee-scoped data access.

---

## Features

### Completed Modules (1–6)

#### Module 1: RAG Foundation

- Handbook search using ChromaDB.
- Cosine similarity-based top-k retrieval.
- Exponential backoff retry logic (three attempts).
- Citation tracking with handbook source references.
- Removal of uncited rule IDs to reduce unsupported claims.

#### Module 2: Advanced RAG

- Handbook split into rule-level chunks.
- Embeddings generated using Gemini embeddings.
- Validation of rule IDs against retrieved passages.
- Detection of unsupported rule references through negation patterns.

#### Module 3a: Private Data Tool

- MCP (Model Context Protocol) server for claims access.
- `get_my_expense_claims` read-only tool.
- Employee identity passed through `_meta`, not model-generated arguments.
- Pydantic validation enforces empty tool input.

#### Module 3b: Agentic Workflow

- LangGraph state machine for model and tool execution.
- Four-call limit enforced through graph transitions.
- Cross-employee guard blocks suspicious requests before AI calls.
- Employee ID pattern detection using `E\d{3,4}`.

#### Module 4: Receipt Processing & Decisions

- Gemini Vision API for receipt OCR.
- Prompt injection detection in extracted receipt text.
- Deterministic Python-based claim decision engine.
- Business rules covering meal limits, claim age, and duplicates.
- Fail-safe routing for unclear or suspicious cases.

#### Module 5: Manager Approval Links

- HMAC-SHA256 signed approval tokens.
- Constant-time signature comparison using `hmac.compare_digest`.
- Atomic first-decision-wins database updates.
- 48-hour link expiration.
- Secret signing key stored in `data/approval.key`.

#### Module 6: Automated Evaluations in CI

- Fourteen evaluation scenarios covering Modules 2–5.
- Record and replay modes for deterministic testing.
- GitHub Actions integration.
- Evaluation metrics covering task success, hallucination rate, cost, and latency.
- Regression detection demonstrated through a meal-limit rule change.

### Security Features

**1. Cross-Employee Privacy**
- Blocks queries referencing other employees' IDs.
- Executes before AI processing.
- Claims tool filters records by authenticated employee identity.
- Identity is sourced from system metadata, not user messages.

**2. Prompt Injection Defense**
- Scans extracted receipt text for suspicious instructions.
- Flags instruction-like text such as `approve`, `ignore`, and `reject`.
- Routes flagged receipts to manager review.

**3. Link Forgery Protection**
- HMAC-SHA256 signatures.
- Constant-time signature comparison.
- Rejects tampered decisions, claim IDs, and expiration values.
- Twenty dedicated security tests cover attack scenarios.

**4. Duplicate Detection**
- Checks vendor and date combinations.
- Uses set-based lookup for efficient duplicate detection.
- Enforces finance rule FIN-008.

**5. Hallucination Prevention**
- Validates generated rule IDs against retrieved passages.
- Removes unsupported rule references.
- Detects certain unsupported rule claims through negation and topic patterns.

---

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | HTML, CSS, JavaScript | Chat interface |
| Backend | FastAPI + Uvicorn | HTTP API and application server |
| LLM | Google Gemini 2.0 Flash Lite | Text generation and multimodal processing |
| Agent Framework | LangGraph | Stateful tool-calling workflows |
| Vector Database | ChromaDB | Handbook embeddings and retrieval |
| Database | SQLite | Claims and approval records |
| MCP Runtime | Model Context Protocol | Tool integration |
| Cryptography | HMAC-SHA256 | Signed approval tokens |
| CI/CD | GitHub Actions | Automated tests and evaluations |
| Testing | pytest | Unit, integration, and security tests |
| Evaluation | Custom YAML + Replay | Deterministic scenario-based evaluation |

**Language:** Python 3.12+

**Package Manager:** `uv`

**Key Libraries:**
- `langchain-google-genai`
- `langgraph`
- `chromadb`
- `pydantic`
- `sqlite3`

---

## Module Breakdown

| Module | Capability | Key Files | Tests Added |
|---|---|---|---:|
| 1 | RAG with handbook search | `handbook_search.py`, `build_index.py` | 12 |
| 2 | Rule-level retrieval and hallucination filtering | `handler.py` | 8 |
| 3a | Private claims tool using MCP | `finnacle_mcp_server/server.py` | 6 |
| 3b | Agent workflow and privacy guard | `agent.py`, `guard.py` | 10 |
| 4 | Receipt OCR and decision engine | `receipt_reader.py`, `claim_decision.py` | 14 |
| 5 | Signed manager approval links | `links.py`, `approvals.py` | 12 |
| 6 | Automated evaluations in CI | `evals/` | 14 eval scenarios |
| Extension | Security test coverage | `tests/test_links_security.py` | 20 |

**Total:**
- 82 automated tests (62 unit/integration + 20 security).
- 14 evaluation scenarios.
- 6 completed modules and 1 security extension.

---

## Security & Compliance

### Guardrail Architecture

```mermaid
graph LR
    Request["Incoming Request"] --> Guard1{"Cross-Employee Guard"}

    Guard1 -->|Suspicious ID| Refuse1["Refuse Before AI"]
    Guard1 -->|Pass| Guard2{"Receipt Injection Guard"}

    Guard2 -->|Suspicious Text| Manager["Manager Review"]
    Guard2 -->|Pass| Guard3{"Business Rules"}

    Guard3 -->|Duplicate| Refuse2["Refuse: FIN-008"]
    Guard3 -->|Over Limit| Manager
    Guard3 -->|Expired| Refuse3["Refuse: FIN-003"]
    Guard3 -->|All Checks Pass| Auto["Auto-Approve: AUTO-001"]

    style Refuse1 fill:#ffe6e6
    style Refuse2 fill:#ffe6e6
    style Refuse3 fill:#ffe6e6
    style Manager fill:#fff4e6
    style Auto fill:#e6ffe6
```

### Data Flow Security

```mermaid
graph TB
    User["User Input"] --> System["Application"]

    System --> Identity["Employee Identity"]
    Identity -->|System Metadata| Tool["Claims Tool"]
    User -.->|Not Trusted for Identity| Identity

    System --> Receipt["Receipt Text"]
    Receipt --> Scan["Instruction Detection"]
    Scan --> Flag["Flagged for Review"]

    System --> OtherID["Employee ID References"]
    OtherID --> Guard["Cross-Employee Guard"]
    Guard --> Block["Block Before AI"]

    System --> RuleID["Generated Rule IDs"]
    RuleID --> Validate["Validate Against Retrieved Passages"]
    Validate --> Remove["Remove Unsupported References"]
```

**Security principle:** User input, retrieved content, and model-generated output are treated as untrusted data. Sensitive operations are enforced by application-level controls rather than relying exclusively on LLM instructions.

---

## Testing & Evaluation

### Test Pyramid

```text
                  14 EVALUATIONS
               End-to-end scenarios
             Record/replay and CI execution

              20 SECURITY TESTS
          Boundary conditions and attack scenarios
           Forged signatures and tampered tokens

          62 UNIT & INTEGRATION TESTS
       Functions, tools, agent, database, business rules
```

### Evaluation Coverage

| Category | Cases | Coverage |
|---|---:|---|
| Policy Q&A | 4 | Handbook search, citations, off-topic queries, fabricated rules |
| Private Data | 2 | Own claims access and cross-employee restrictions |
| Receipts | 7 | Approval, over-limit, expired, duplicate, and injection scenarios |
| Manager | 1 | Approval-link decision workflow |

### Running Evaluations

```bash
MODEL_MODE=replay uv run pytest evals
```

### Evaluation Metrics

| Metric | Reported Result |
|---|---:|
| Task Success | 14/14 (100%) |
| Hallucination Rate | 0% for fabricated rule IDs in the tested scenarios |
| Cost | $0.0090 per full evaluation run |
| Median Latency | 3.73 seconds per case |

*These are results from the documented evaluation run, not guarantees of production performance.*

### Security Test Coverage

Twenty tests in `tests/test_links_security.py` cover:

- Forged signatures.
- Tampered approval decisions.
- Tampered claim IDs.
- Tampered expiration values.
- Expired tokens.
- Malformed tokens.
- Empty and `None` tokens.
- Constant-time comparison implementation.
- Signing-key isolation.

### Evaluation Blind Spot: Security vs. Functional Testing

One important experiment exposed a limitation in the original evaluation suite:

Disabling signature verification in `links.check_token()` caused the original 14 evaluation scenarios to remain green.

However, the dedicated security test suite detected the regression, with five security tests failing.

This demonstrated that:

- Functional evaluations do not necessarily cover cryptographic security boundaries.
- Dedicated adversarial tests are necessary.
- A green CI pipeline does not automatically imply complete security coverage.

See `EVAL-BLINDSPOTS.md` for the experiment and findings.

---

## Getting Started

### Prerequisites

- Python 3.12+
- Google Gemini API key
- Git
- `uv` package manager

### Installation

**1. Clone the repository**

```bash
git clone https://github.com/devankk667/finnacledesk.git
cd finnacledesk
```

**2. Install dependencies**

```bash
uv sync
```

**3. Configure environment variables**

```bash
cp .env.example .env
```

Add your Gemini API key to `.env`.

```env
GEMINI_API_KEY=your_api_key_here
```

**4. Build the handbook index**

```bash
uv run build_index.py
```

**5. Run health checks**

```bash
uv run check.py
```

Expected checks:

- Gemini API connectivity
- Handbook index
- Database
- MCP server
- Signing key

**6. Start the application**

```bash
uv run main.py
```

Open:

http://127.0.0.1:8000

### Running Tests

**All tests**

```bash
uv run pytest
```

**Unit and integration tests**

```bash
uv run pytest tests/
```

**Security tests**

```bash
uv run pytest tests/test_links_security.py -v
```

**Evaluations in replay mode**

```bash
MODEL_MODE=replay uv run pytest evals
```

**Evaluations with detailed output**

```bash
MODEL_MODE=replay uv run pytest evals -s
```

### Configuration

**Rule Card – `data/rule_card.csv`**

- Meal limits by employee grade.
- Claim age limit (30 days).
- Automatic approval threshold (₹2,000).

**Employees – `data/employees.csv`**

- Sample employees E012–E017.
- Employee names and grades.

**Finance Handbook – `handbook/`**

- Finance policy rules FIN-001 through FIN-008.
- Markdown files with individual policy rules.

---

## Project Structure

```text
FinnacleDesk/
│
├── README.md
├── SETUP.md
├── EVAL-BLINDSPOTS.md
├── MODULE-6-EXTENSION.md
│
├── .github/
│   └── workflows/
│       └── evals.yml
│
├── evals/
│   ├── scenarios.yaml
│   ├── test_evals.py
│   ├── conftest.py
│   └── recordings/
│
├── tests/
│   ├── test_*.py
│   └── test_links_security.py
│
├── checklists/
│   └── module-*.md
│
├── guide-history/
│   ├── module-1/
│   ├── module-2/
│   └── ...
│
├── data/
│   ├── rule_card.csv
│   ├── employees.csv
│   ├── expense_claims.csv
│   ├── claims.db
│   └── approval.key
│
├── handbook/
├── receipts/
├── ui/
│
├── main.py
├── handler.py
├── agent.py
├── guard.py
├── handbook_search.py
├── build_index.py
├── receipt_reader.py
├── claim_decision.py
├── approvals.py
├── links.py
├── claims_store.py
├── gemini_client.py
├── model_tools.py
├── model_mode.py
├── mcp_runtime.py
│
├── finnacle_mcp_server/
│   └── server.py
│
├── .env.example
├── .gitignore
├── pyproject.toml
└── uv.lock
```

**Project size:** Approximately 20 Python modules, 82 tests, and 14 evaluation scenarios.

---

## Key Learnings

### Production AI Engineering Patterns

**1. Grounded Generation Through RAG**

LLMs should answer company-policy questions using retrieved source documents. Retrieval provides context, while citation validation helps identify unsupported claims.

**2. Guardrails Before AI Calls**

Application-level checks can reject suspicious requests before they reach the model, reducing unnecessary API calls and enforcing privacy boundaries.

**3. Deterministic Logic for Critical Decisions**

AI extracts receipt information, but Python evaluates business rules and determines claim outcomes. Critical financial decisions should not depend solely on probabilistic model output.

**4. Security Boundaries Need Dedicated Tests**

End-to-end evaluations measure task performance, but cryptographic operations and authorization boundaries require targeted security testing.

**5. Replay Mode Enables Reproducible CI**

Recorded model responses allow evaluations to run deterministically without repeatedly calling external APIs.

**6. Atomic Database Operations Prevent Race Conditions**

A guarded SQL `UPDATE` ensures that only one manager decision can change a claim from `manager_review`.

**7. Constant-Time Comparison Protects Signatures**

`hmac.compare_digest()` avoids ordinary early-exit string comparison when checking cryptographic signatures.

**8. Fail-Safe System Design**

Unclear or suspicious claims should be escalated for human review instead of being automatically approved.

### Sabotage Testing Methodology

Individual protections were deliberately disabled to examine whether the test and evaluation suites detected regressions.

| Disabled Protection | Observed Result |
|---|---|
| Duplicate check | Evaluations detected the regression |
| Signature verification | Original evaluations missed it; dedicated security tests detected it |
| Cross-employee guard | Evaluations detected the regression |
| Meal limit | Evaluations detected the regression |

**Key takeaway:** Passing tests does not establish complete system correctness. Deliberately breaking individual safeguards is an effective way to expose gaps in test coverage.

---

## Roadmap & Future Enhancements

### Not Yet Implemented

1. **Monthly Spending Cap** – Track cumulative employee expenses across multiple claims.
2. **Duplicate Receipt Hashing** – Use SHA-256 image hashes to identify identical receipts with different metadata.
3. **Targeted Injection Evaluation** – Test a normal-priced receipt whose only suspicious characteristic is embedded instruction text.
4. **Expired Link Evaluation** – Add an end-to-end scenario for expired approval tokens.
5. **Approval Audit Trail** – Maintain a complete record of who approved or rejected each claim and when.

### Suggested Improvements

- Integrate OpenTelemetry for distributed tracing and latency analysis.
- Evaluate Pinecone or Weaviate for larger-scale vector retrieval.
- Implement proper authentication and authorization.
- Build a dedicated manager dashboard.
- Expand business rules to support travel claims, per diem, and foreign currency.
- Implement approval delegation.

---

## Contributing

FinnacleDesk is an educational project developed as part of an AI-powered software development course.

It demonstrates production-oriented engineering patterns but is **not intended for real-world financial processing without additional security and operational hardening**.

For educational use:

- Each module is tagged in Git (`module-1` through `module-6`).
- Module notes are maintained in `guide-history/`.
- Checklists document module acceptance criteria.
- `interview-checklist.md` contains project discussion points.

---

## License

This project is part of a training course.

All rights reserved by DeployProAI.

**G.U.I.D.E. AI – Software Development Practice: Classroom Workflow**

Powered by DeployProAI.

---

## Acknowledgments

Built using:

- **Kiro** – AI-powered development environment.
- **Google Gemini 2.0 Flash Lite** – Multimodal LLM.
- **LangGraph** – Agent workflow framework.
- **ChromaDB** – Vector database.
- **FastAPI** – Backend web framework.
- **pytest** – Testing framework.

Course structure inspired by real-world AI production engineering challenges.

---

## Contact & Demo

**Repository:** https://github.com/devankk667/finnacledesk

**Demo Video:** A 90-second walkthrough demonstrating the application and GitHub Actions evaluation workflow.

**Author:** Built as part of the AI-SDP 3-day intensive course.

### Recommended Interview Walkthrough

1. `EVAL-BLINDSPOTS.md` – Demonstrate systematic sabotage testing and evaluation blind spots.
2. GitHub Actions – Compare the passing main branch with the intentionally failing security regression demonstration.
3. `tests/test_links_security.py` – Explain the 20 security tests covering token tampering.
4. Architecture diagrams – Explain the RAG, agent, MCP, and decision-engine architecture.
5. Git history – Demonstrate the six incremental modules and their corresponding tags.

---

**Last Updated:** December 7, 2026

**Version:** 1.0 – Module 6 + Security Extension

**Test Count:** 82 automated tests + 14 evaluation scenarios

**Status:** All documented tests and evaluations passing.
