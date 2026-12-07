# FinnacleDesk - AI-Powered Finance Help Desk

**An intelligent expense claims assistant with RAG, agentic workflows, and automated compliance checks**

Built as part of a 3-day intensive course on AI-powered software development, FinnacleDesk demonstrates production-grade patterns for LLM-based systems: retrieval-augmented generation, tool-calling agents, guardrails, security boundaries, and continuous evaluation.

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

---

## Overview

FinnacleDesk helps employees submit expense claims and get instant answers about company finance policies. The system:

- **Answers policy questions** using RAG over a handbook of finance rules
- **Processes receipt images** with OCR and Gemini's vision capabilities
- **Automatically approves or refuses claims** based on configurable business rules
- **Protects employee privacy** with cross-employee guards and secure data access
- **Routes complex cases to managers** via cryptographically signed approval links
- **Runs automated evals** on every GitHub push to catch regressions

Built module-by-module over 6 modules, each adding a production-ready capability.

---

## System Architecture

### High-Level Architecture

```mermaid
graph TB
    User[👤 Employee] -->|HTTP| UI[Web UI<br/>ui/index.html]
    UI -->|POST /api/chat| Server[FastAPI Server<br/>main.py]
    
    Server -->|handle| Handler[Handler<br/>handler.py]
    
    Handler -->|RAG| Search[Handbook Search<br/>handbook_search.py]
    Search -->|vector search| ChromaDB[(ChromaDB<br/>chroma_data/)]
    
    Handler -->|agent workflow| Agent[LangGraph Agent<br/>agent.py]
    Agent -->|call tool| MCP[MCP Runtime<br/>mcp_runtime.py]
    MCP -->|stdio| Tools[Claims Tool<br/>finnacle_mcp_server/]
    
    Agent -->|vision + OCR| Receipt[Receipt Reader<br/>receipt_reader.py]
    Receipt -->|decide| Rules[Decision Engine<br/>claim_decision.py]
    Rules -->|read rules| RuleCard[(rule_card.csv)]
    Rules -->|check duplicates| ClaimsDB[(claims.db)]
    
    Handler -->|check| Guard[Cross-Employee Guard<br/>guard.py]
    Guard -.->|refuse before AI| Handler
    
    Agent -->|call| Gemini[Google Gemini API]
    
    Manager[👔 Manager] -->|click link| Approval[Approval Pages<br/>approval_pages.py]
    Approval -->|verify HMAC| Links[Signed Links<br/>links.py]
    Links -->|atomic UPDATE| ClaimsDB
    
    CI[GitHub Actions] -->|on push| Evals[Eval Suite<br/>evals/]
    Evals -->|replay mode| Handler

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
    participant User as 👤 Employee
    participant UI as Web UI
    participant Handler as handler.py
    participant Guard as guard.py
    participant Search as handbook_search.py
    participant Gemini as Gemini API
    participant Agent as agent.py

    User->>UI: "What is my meal limit?"
    UI->>Handler: POST /api/chat {text, asker}
    
    Handler->>Guard: check for cross-employee question
    Guard-->>Handler: OK (no other employee ID)
    
    Handler->>Search: search("meal limit")
    Search->>Search: embed query
    Search->>ChromaDB: similarity search
    ChromaDB-->>Search: top 3 passages
    Search-->>Handler: passages with FIN-001
    
    Handler->>Agent: answer(question, passages, asker)
    Agent->>Gemini: call with passages
    Gemini-->>Agent: "Your meal limit is ₹2,500 (FIN-001)"
    
    Agent->>Agent: check sources (FIN-001 in passages ✓)
    Agent-->>Handler: reply + citations
    
    Handler->>Handler: found_rule_ids (keep only cited rules)
    Handler-->>UI: {reply, citations, tokens}
    UI-->>User: Display answer with sources

    Note over Guard: Runs BEFORE any AI call<br/>Blocks cross-employee queries
    Note over Search: Retrieval-Augmented Generation<br/>Vector DB (ChromaDB)
    Note over Agent: LangGraph workflow<br/>4-call limit
```

### Request Flow: Employee Submits Receipt

```mermaid
sequenceDiagram
    participant User as 👤 Employee
    participant UI as Web UI
    participant Handler as handler.py
    participant Agent as agent.py
    participant Receipt as receipt_reader.py
    participant Gemini as Gemini Vision
    participant Rules as claim_decision.py
    participant DB as claims.db

    User->>UI: Upload receipt image
    UI->>Handler: POST /api/chat {image, asker}
    
    Handler->>Agent: process receipt
    Agent->>Receipt: read_receipt(image)
    
    Receipt->>Gemini: Vision API (OCR)
    Gemini-->>Receipt: {amount: 450, vendor, date, category}
    
    Receipt->>Receipt: check for order text<br/>("ignore", "approve")
    Receipt-->>Agent: receipt data
    
    Agent->>Rules: decide_claim(receipt, employee)
    
    Rules->>DB: check duplicates<br/>(vendor, date)
    DB-->>Rules: no duplicate ✓
    
    Rules->>Rules: check meal limit (₹2500)
    Rules->>Rules: check age (30 days)
    Rules->>Rules: check AUTO-001 (₹2000 max)
    
    Rules-->>Agent: decision: approved, rule: AUTO-001
    
    Agent->>DB: INSERT claim (status: approved)
    Agent-->>Handler: {decision, rule, claim_id}
    
    Handler-->>UI: Display approval
    UI-->>User: "Claim approved automatically"

    Note over Receipt: Prompt injection guard<br/>Rejects receipts with "approve"/"ignore"
    Note over Rules: Pure Python decision<br/>No AI, deterministic
    Note over DB: SQLite with atomic updates
```

### Request Flow: Manager Approval Link

```mermaid
sequenceDiagram
    participant System as FinnacleDesk
    participant DB as claims.db
    participant Approval as approvals.py
    participant Links as links.py
    participant Manager as 👔 Manager
    participant Browser as Web Browser

    System->>DB: INSERT claim<br/>(status: manager_review)
    
    System->>Approval: request_approval(claim)
    Approval->>Links: make_token(claim_id, "approve", expiry, key)
    Links->>Links: sign(payload, HMAC-SHA256)
    Links-->>Approval: approve_token
    
    Approval->>Links: make_token(claim_id, "reject", expiry, key)
    Links-->>Approval: reject_token
    
    Approval-->>System: {approve_link, reject_link}
    System->>Manager: Email with links<br/>(expires in 48h)
    
    Manager->>Browser: Click approve_link
    Browser->>Approval: GET /approve?t=<token>
    
    Approval->>Links: check_token(token, key, now)
    Links->>Links: parse token
    Links->>Links: hmac.compare_digest(signature)
    Links->>Links: check expiry
    Links-->>Approval: outcome: "ok"
    
    Approval->>DB: BEGIN TRANSACTION
    Approval->>Links: record_decision(claim_id, "approved")
    
    Links->>DB: UPDATE claims<br/>SET status='approved', decided_by='manager'<br/>WHERE claim_id=? AND status='manager_review'
    
    DB-->>Links: rowcount = 1 (first click)
    Links-->>Approval: first = True
    
    Approval->>DB: UPDATE approval_requests<br/>SET decision='approve', decided_at=now
    Approval->>DB: COMMIT
    
    Approval-->>Browser: "Decision recorded: approved"
    Browser-->>Manager: Success page

    Note over Links: HMAC-SHA256 signature<br/>Constant-time comparison
    Note over DB: Atomic "first click wins"<br/>Guarded UPDATE
```

### Agent Architecture (LangGraph)

```mermaid
graph TB
    Start([Agent Entry]) -->|question + passages| Model[Model Step]
    Model -->|generate response| Check{Call count < 4?}
    
    Check -->|No| Stop([Return Answer])
    Check -->|Yes| Tool{Tool called?}
    
    Tool -->|No| Stop
    Tool -->|Yes| ToolStep[Tool Step]
    
    ToolStep -->|get_my_expense_claims| MCP[MCP Server]
    MCP -->|read claims.db| DB[(claims.db)]
    DB -->|filter by employee_id| MCP
    MCP -->|return claims| ToolStep
    
    ToolStep -->|decide_claim_from_receipt| Receipt[Receipt Reader]
    Receipt -->|vision API| Gemini[Gemini]
    Gemini -->|OCR result| Receipt
    Receipt -->|decide| Rules[Decision Engine]
    Rules -->|approved/refused/review| Receipt
    Receipt -->|save to DB| DB
    Receipt -->|result| ToolStep
    
    ToolStep -->|increment count| Model

    style Model fill:#e1f5ff
    style ToolStep fill:#fff4e6
    style Check fill:#ffe6e6
    style Tool fill:#ffe6e6
    style Stop fill:#e6ffe6

    Note1[Max 4 AI calls per request]
    Note2[Tool execution is synchronous]
    Note3[Identity passed via _meta]
```

---

## Features

### ✅ Completed (Modules 1-6)

#### Module 1: RAG Foundation
- Handbook search using ChromaDB vector database
- Cosine similarity with top-k retrieval
- Exponential backoff retry logic (3 attempts)
- Citation tracking (sources marked "Found in Handbook")
- Hallucination prevention (removes uncited rule IDs)

#### Module 2: Advanced RAG
- Split handbook into rule-level chunks
- Embed passages with Gemini embeddings
- Filter made-up rule IDs before returning answer
- Detect "no such rule" claims via negation patterns

#### Module 3a: Private Data Tool
- MCP (Model Context Protocol) server for claims tool
- `get_my_expense_claims` - read-only, employee-scoped
- Identity passed via `_meta`, never from model output
- Pydantic model enforces empty input (no tampering)

#### Module 3b: Agentic Workflow
- LangGraph state machine (model step → tool step → model step)
- 4-call limit enforced via graph edge
- Cross-employee guard blocks queries before any AI call
- Pattern match on employee IDs (E\d{3,4})

#### Module 4: Receipt Processing & Decisions
- Gemini Vision API for OCR
- Prompt injection detection (order text: "approve", "ignore", "reject")
- Pure Python decision engine (no AI in claim approval)
- Three business rules: meal limit, claim age, duplicate check
- Fail-safe: unclear cases go to manager review

#### Module 5: Manager Approval Links
- HMAC-SHA256 signed tokens (claim_id.decision.expiry.signature)
- Constant-time signature comparison (`hmac.compare_digest`)
- Atomic "first click wins" (guarded UPDATE with row count check)
- 48-hour link expiry
- Secret key (32 bytes) stored in `data/approval.key`

#### Module 6: Automated Evals in CI
- 14 eval cases covering Modules 2-5 manual checks
- Record & replay mode (no API key needed in CI)
- GitHub Actions runs evals on every push
- Metrics: task success, hallucination rate, cost, latency
- Catches broken rules automatically (demonstrated with meal limit change)

### 🔒 Security Features

1. **Cross-Employee Privacy**
   - Guard blocks queries about other employees' data
   - Pattern match runs before any AI call
   - Tool reads only the requesting employee's claims
   - Identity from system metadata, never user input

2. **Prompt Injection Defense**
   - Receipt text scanned for command words
   - Receipts with "approve"/"ignore"/"reject" flagged
   - Sent to manager review, never auto-approved

3. **Link Forgery Protection**
   - HMAC-SHA256 signatures (64 hex chars)
   - Constant-time comparison (timing attack resistant)
   - Tampered decision/claim_id/expiry rejected
   - 20 security tests cover attack scenarios

4. **Duplicate Detection**
   - Set-based check: (vendor, date) pairs
   - O(1) lookup per claim
   - Rule FIN-008 enforced

5. **Hallucination Prevention**
   - Made-up rule IDs removed before display
   - Only cited sources shown to user
   - "No such rule" detected by negation + topic words

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | HTML, CSS, JavaScript | Simple chat interface at `127.0.0.1:8000` |
| **Backend** | FastAPI + Uvicorn | Async HTTP server with hot reload |
| **LLM** | Google Gemini 2.0 Flash Lite | Free tier, multimodal (text + vision) |
| **Agent Framework** | LangGraph | State machine for tool-calling workflows |
| **Vector DB** | ChromaDB | Persistent embeddings for handbook search |
| **Database** | SQLite | Claims, approval requests, compliance checks |
| **MCP Runtime** | Model Context Protocol | Secure tool server (stdio transport) |
| **Signing** | HMAC-SHA256 | Cryptographic link signatures |
| **CI/CD** | GitHub Actions | Automated tests + evals on every push |
| **Testing** | pytest | 82 tests (62 unit + 20 security) |
| **Evals** | Custom YAML + replay | 14 scenarios, deterministic |

**Language:** Python 3.12  
**Package Manager:** `uv` (fast, deterministic dependency resolver)  
**Key Libraries:** `langchain-google-genai`, `langgraph`, `chromadb`, `pydantic`, `sqlite3`

---

## Module Breakdown

Each module builds one production capability:

| Module | What It Adds | Key Files | Tests Added |
|--------|-------------|-----------|-------------|
| **1** | RAG with handbook search | `handbook_search.py`, `build_index.py` | 12 |
| **2** | Rule-level chunks, hallucination filter | `handler.py` (found_rule_ids) | 8 |
| **3a** | Private claims tool (MCP) | `finnacle_mcp_server/server.py` | 6 |
| **3b** | Agent + guard | `agent.py`, `guard.py` | 10 |
| **4** | Receipt OCR + decision engine | `receipt_reader.py`, `claim_decision.py` | 14 |
| **5** | Signed manager approval links | `links.py`, `approvals.py` | 12 |
| **6** | Automated evals in CI | `evals/scenarios.yaml`, `.github/workflows/evals.yml` | 0 (evals, not tests) |
| **Extension** | Security test coverage | `tests/test_links_security.py` | 20 |

**Total:** 82 tests, 14 evals, 6 modules + 1 extension

---

## Security & Compliance

### Guardrails

```mermaid
graph LR
    Request[Incoming Request] --> Guard1{Cross-Employee<br/>Guard}
    Guard1 -->|Contains E012-E999| Refuse1[❌ Refuse<br/>No AI Call]
    Guard1 -->|Clean| Guard2{Receipt<br/>Injection Guard}
    
    Guard2 -->|Has order text| Manager[⚠️ Manager Review]
    Guard2 -->|Clean| Guard3{Business<br/>Rules}
    
    Guard3 -->|Duplicate| Refuse2[❌ Refuse<br/>FIN-008]
    Guard3 -->|Over limit| Manager
    Guard3 -->|Too old| Refuse3[❌ Refuse<br/>FIN-003]
    Guard3 -->|All pass| Auto[✅ Auto-Approve<br/>AUTO-001]

    style Refuse1 fill:#ffe6e6
    style Refuse2 fill:#ffe6e6
    style Refuse3 fill:#ffe6e6
    style Manager fill:#fff4e6
    style Auto fill:#e6ffe6
```

### Data Flow Security

```mermaid
graph TB
    User[User Input] -->|Never trusted| System[System]
    
    System -->|Extract| Identity[Employee ID]
    Identity -->|From _meta only| Tool[Claims Tool]
    Identity -.->|Never from| UserMsg[User Message]
    
    System -->|Extract| Receipt[Receipt Text]
    Receipt -->|Scan for| Orders[Order Words]
    Orders -->|"approve", "reject"| Flag[⚠️ Flagged]
    
    System -->|Extract| OtherID[Other Employee IDs]
    OtherID -->|Pattern: E\d+| Guard[Cross-Employee Guard]
    Guard -->|Before AI call| Block[❌ Block]
    
    System -->|Extract| RuleID[Rule IDs]
    RuleID -->|Check against| Passages[Retrieved Passages]
    Passages -->|Not in sources| Remove[Remove from Answer]

    style UserMsg fill:#ffe6e6
    style Flag fill:#ffe6e6
    style Block fill:#ffe6e6
    style Remove fill:#ffe6e6
```

---

## Testing & Evaluation

### Test Pyramid

```
                  🔺 14 Evals
                 (End-to-end scenarios)
              Replay mode, CI on every push
         
           🔺🔺🔺 20 Security Tests
          (Boundary conditions, attack scenarios)
       Forged signatures, tampered payloads
    
   🔺🔺🔺🔺🔺 62 Unit & Integration Tests
  (Functions, tools, agent, database, rules)
Fast feedback, run locally before commit
```

### Eval Suite Coverage

| Category | Cases | What It Tests |
|----------|-------|--------------|
| **Policy Q&A** | 4 | Handbook search, citations, off-topic, made-up rules |
| **Private Data** | 2 | Own claims shown, others' claims refused |
| **Receipts** | 8 | Auto-approve, over-limit, too-old, duplicate, hidden instruction |
| **Manager** | 1 | First-click-wins, valid token twice |

**Run locally:**
```bash
MODEL_MODE=replay uv run pytest evals
```

**CI runs:** Every push to `main`, every tag, every PR

**Metrics reported:**
- Task success: 14 of 14 passed (100%)
- Hallucination rate: 0% (no made-up rule IDs)
- Cost: $0.0090 per full eval run (Gemini pricing)
- Latency: 3.73s median per case

### Security Test Coverage (Module 6 Extension)

20 tests in `tests/test_links_security.py` cover:

- ✅ Forged signatures rejected
- ✅ Tampered decisions rejected
- ✅ Tampered claim IDs rejected
- ✅ Tampered expiry rejected
- ✅ Expired tokens rejected
- ✅ Malformed tokens rejected
- ✅ Empty/None tokens rejected
- ✅ Constant-time comparison verified (code review test)
- ✅ Different keys properly isolated

**Demonstrated blind spot:** Disabling signature verification in `links.check_token()` causes 5 security tests to fail immediately, while original 14 evals stay green. See `EVAL-BLINDSPOTS.md` for research details.

---

## Getting Started

### Prerequisites

- Python 3.12+
- Google Gemini API key (free tier)
- Git

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/devankk667/finnacledesk.git
   cd finnacledesk
   ```

2. **Install dependencies:**
   ```bash
   uv sync
   ```

3. **Set up environment:**
   ```bash
   cp .env.example .env
   # Edit .env and add your GEMINI_API_KEY
   ```

4. **Build the handbook index:**
   ```bash
   uv run build_index.py
   ```

5. **Run health checks:**
   ```bash
   uv run check.py
   ```
   Should see: ✓ Gemini, ✓ Index, ✓ Database, ✓ MCP server, ✓ Signing key

6. **Start the server:**
   ```bash
   uv run main.py
   ```
   Visit `http://127.0.0.1:8000`

### Running Tests

```bash
# All tests (82 tests)
uv run pytest

# Just unit tests
uv run pytest tests/

# Just security tests
uv run pytest tests/test_links_security.py -v

# Evals (use replay mode to avoid API calls)
MODEL_MODE=replay uv run pytest evals

# Evals with metrics
MODEL_MODE=replay uv run pytest evals -s
```

### Configuration

**Rule Card** (`data/rule_card.csv`):
- Meal limits by employee grade
- Claim age limit (30 days)
- AUTO-001 threshold (₹2,000)

**Employees** (`data/employees.csv`):
- Sample employees E012-E017
- Names and grades

**Handbook** (`handbook/`):
- Finance policy rules (FIN-001 to FIN-008)
- Markdown files, one rule per file

---

## Project Structure

```
FinnacleDesk/
├── README.md                          ← You are here
├── SETUP.md                           ← Detailed setup instructions
├── EVAL-BLINDSPOTS.md                 ← Security research findings
├── MODULE-6-EXTENSION.md              ← Extension documentation
│
├── .github/workflows/
│   └── evals.yml                      ← GitHub Actions: run evals on push
│
├── evals/
│   ├── scenarios.yaml                 ← 14 eval cases
│   ├── test_evals.py                  ← Eval runner
│   ├── conftest.py                    ← Pytest fixtures
│   └── recordings/                    ← Recorded Gemini responses
│
├── tests/
│   ├── test_*.py                      ← 62 unit & integration tests
│   └── test_links_security.py         ← 20 security tests (Module 6 ext)
│
├── checklists/
│   └── module-*.md                    ← Acceptance criteria per module
│
├── guide-history/
│   ├── module-1/                      ← Notes from each module
│   ├── module-2/
│   └── ...
│
├── data/
│   ├── rule_card.csv                  ← Business rules (configurable)
│   ├── employees.csv                  ← Employee roster
│   ├── expense_claims.csv             ← Seed data
│   ├── claims.db                      ← SQLite database (auto-created)
│   └── approval.key                   ← HMAC signing key (auto-created)
│
├── handbook/                          ← Finance policy rules (Markdown)
├── receipts/                          ← Test receipt images (RC-*.png)
├── ui/                                ← Web interface (HTML/CSS/JS)
│
├── main.py                            ← FastAPI server entry point
├── handler.py                         ← Request handler (orchestrates everything)
├── agent.py                           ← LangGraph agent (tool-calling workflow)
├── guard.py                           ← Cross-employee guard (before AI call)
├── handbook_search.py                 ← RAG: search handbook with ChromaDB
├── build_index.py                     ← Index builder for handbook
├── receipt_reader.py                  ← Gemini Vision OCR + injection guard
├── claim_decision.py                  ← Pure Python decision engine
├── approvals.py                       ← Manager approval pages & logic
├── links.py                           ← Signed token creation & verification
├── claims_store.py                    ← Database access layer
├── gemini_client.py                   ← Gemini API client with retries
├── model_tools.py                     ← Tools for agent (decide_claim, etc.)
├── model_mode.py                      ← Live/record/replay mode for evals
├── mcp_runtime.py                     ← MCP server launcher
│
├── finnacle_mcp_server/
│   └── server.py                      ← MCP tool: get_my_expense_claims
│
├── .env                               ← API keys (not committed)
├── .env.example                       ← Template for .env
├── .gitignore                         ← Git ignore rules
├── pyproject.toml                     ← Python project config
└── uv.lock                            ← Locked dependencies
```

**Total:** ~20 Python modules, 82 tests, 14 evals, 6 modules completed

---

## Key Learnings

### Production AI Patterns

1. **RAG is not optional.** Grounding LLM responses in retrieved documents prevents hallucination and provides verifiable sources.

2. **Guardrails before AI calls save tokens and money.** The cross-employee guard blocks 100% of privacy violations without an API call.

3. **Pure code for critical decisions.** Claim approval uses deterministic Python logic, not LLM judgment. AI reads receipts; code decides.

4. **Security boundaries need unit tests.** End-to-end evals test user flows, but attack scenarios (forged signatures, tampered links) require targeted tests.

5. **Replay mode enables free CI.** Recording Gemini responses once and replaying them in CI means zero API cost and deterministic test results.

6. **Atomic database operations prevent race conditions.** "First click wins" uses a single guarded UPDATE, not read-then-write.

7. **Constant-time comparison for secrets.** Use `hmac.compare_digest`, never `==`, to prevent timing attacks.

8. **Fail-safe design.** Unclear cases (unusual categories, hidden instructions, high amounts) go to humans. The system says "I don't know" rather than guessing.

### Sabotage Testing Methodology

Disabling protections one at a time revealed blind spots:
- **Duplicate check disabled** → evals caught it ✅
- **Signature verification disabled** → evals missed it ❌ (blind spot)
- **Cross-employee guard disabled** → evals caught it ✅
- **Meal limit disabled** → evals caught it ✅

**Takeaway:** Green tests ≠ complete coverage. Systematic sabotage finds gaps that code review misses.

---

## Roadmap / Future Enhancements

### Not Built (But Designed)

1. **Monthly spending cap** - cumulative limit across claims (not tested by evals either)
2. **Duplicate receipt hash** - SHA-256 of image to catch identical receipts with different metadata
3. **Targeted injection case** - eval with normal-priced meal whose only sin is hidden instruction
4. **Link expiry test** - eval that submits an expired token
5. **Approval audit trail** - table of who decided what and when (partially built, not fully tested)

### Suggested Next Steps

- Add OpenTelemetry tracing for latency analysis
- Replace ChromaDB with Pinecone/Weaviate for production scale
- Add user authentication (currently uses hardcoded employee IDs)
- Build a manager dashboard (current interface is employee-only)
- Add more business rules (travel claims, per diem, foreign currency)
- Implement approval delegation (manager can assign to another manager)

---

## Contributing

This is a learning project built as part of a course. It demonstrates production patterns but is not intended for real-world use without substantial hardening (authentication, authorization, rate limiting, monitoring, etc.).

**For educational use:**
- Each module is tagged in Git (`module-1` through `module-6`)
- Module notes are in `guide-history/`
- Checklists explain what each module must pass
- Interview checklist in `interview-checklist.md` has talking points

---

## License

This project is part of a training course. All rights reserved by DeployProAI.

**G.U.I.D.E. AI-Software Development Practice: Classroom Workflow**  
Powered by DeployProAI

---

## Acknowledgments

Built with:
- **Kiro** - AI-powered development environment
- **Google Gemini 2.0 Flash Lite** - Multimodal LLM (free tier)
- **LangGraph** - Agent workflow framework
- **ChromaDB** - Vector database
- **FastAPI** - Modern Python web framework
- **pytest** - Testing framework

Course structure inspired by real-world AI production challenges.

---

## Contact & Demo

**Repository:** https://github.com/devankk667/finnacledesk  
**Demo video:** (Record a 90-second walkthrough of red-then-green GitHub Actions run)  
**Author:** Built as part of AI-SDP 3-day intensive course

**For interviews, show:**
1. `EVAL-BLINDSPOTS.md` - systematic sabotage research
2. GitHub Actions - main (green ✅) vs. eval-blindspot-demo (red ❌)
3. `tests/test_links_security.py` - 20 security tests that catch tampering
4. Architecture diagrams (this README)
5. Git history - 6 modules, each tagged, each module's notes in `guide-history/`

---

**Last Updated:** December 7, 2026  
**Version:** 1.0 (Module 6 + Security Extension Complete)  
**Test Count:** 82 tests + 14 evals  
**Status:** ✅ All tests pass, all evals pass, blind spot closed
