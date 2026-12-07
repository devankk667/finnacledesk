# Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.

1.the chat page ui sends a message to Fastapi server which calls handle() in handler.py, searches the handbook index(chromadb) asks gemini and checks the sources 
in module 3a added a private-data tool , get_my_expense_claims, to the mcp-server/server.py, which runs as a Seperate MCP server. a fresh connection is opened per message when desk reaches mpc_runtime.py and passes who is asking in the requestss meta. i would not fold the tool server in the handler as keeping tools behind the MCP can mean model could speak protocol which could lead to using of these,  so the server trusts the model with an identity
added agent a langgraph Stategraph in agent.answer() with a modelstep tool step, and edge checking the 4-call limit

2.desk answers only from handbook rules of the search which is retreieved, marks them as Found in Notebook if the real rule supports. there is plain rule call in python with no ai call , it keeps the rule ids tha appear in the search passages each once, So the made up id would never be shown as a source as citation  , found _rule_ids()  which keepss the FIN-099 out , no ai call that save tokens, only the ids the search are returned. Module 6 adds 14 automated eval cases in evals/scenarios.yaml that run on every GitHub push in replay mode (using pre-recorded answers). The evals verify task success (14 of 14 passed), 0% hallucination rate (no made-up rule IDs), and security (hidden instruction receipt goes to manager review, never auto-approved). 
3. no input is taken at all by the get_my_expense_claims tool so the ai model will not be able to know anyones name in real, even if a tricky prompt used. reads before that who is asking with the help of metadata request, if its missing error raised naming the missing asker, and an empty input is enforced with a Pydantic model that  accpets no fields.guard.refusal_for() refuses cross-employee questions before any ai call , so the agent stops after 4 AI calls. The model is only allowed to read reciepts due to the rules , the decision is pure python based and any thing unclear is sent for manager review. The agent isn't allowed to decide flagged claims or to forge/alter a manager's decision.Enforced three ways: 1:lagged claims route to a human  2: each link is HMAC-SHA256-signed over claim_id.decision.expiry, verified with hmac.compare_digest 3:"first click wins" is a single guarded UPDATE whose row count tells you if your click was first no read-then-write gap where two clicks could both pass.
4.call_gemini() tries upto 3 times with growing weigtth then desk replies with a friendly having trouble connecting
5.only the handbook rules and the questions go to the gemini and all the data is made up .
the tools asker is never taken from message or written by the model,only supplied by the system via _meta, only claims of the person asking seen by model.akser is never through the message , only the system supplies it via _meta and the cross employees questioned are blocked by the guard before it reaches the model.
6.cosine similarity usssed, the top k passages i.e score=1-dsitance. agent: a graph (model step, tool step, limit edge) that doesnt loop forever.Guard: a pattern match on staff ids before any ai call.Duplicates are handled with a use of set of vendor,date pair built from earlier claims, so this results in one check as one lookup .HMAC-SHA256 + compare_digest for tamper-proof, constant-time link verification; a guarded UPDATE with row-count semantics for atomic "first click wins."
7.every reply shows geminis real token counts with the handbook added .two or three AI calls per message (decide tool, then answer); the 4-call cap bounds the worst case. Module 6 evals show the full run cost: 16 AI calls with 16,752 input and 1,598 output tokens, estimated at $0.0090 for the complete eval suite at Gemini 3.5 Flash-Lite pricing. Median latency is 3.73 seconds per case over 12 cases that call Gemini.
8.three RAG functions in Module 2 (split_into_rules(), search(), found_rule_ids()) and the get_my_expense_claims tool in Module 3a; Git tags mark each module. One Kiro recommendation rejected: for the missing-asker error it suggested "Authentication required: unable to determine who is asking", but I kept wording that names the asker, because the regression test checks for that word.3 RAG functions (M2), the claims tool (3a), and the guard + agent (3b); tags mark each. Rejected Kiro's "Authentication required…" error wording because the test needs the word "asker".Built decide_claim() in Module 4 (pure function, three rules, fail-safe to manager); tagged module-4.


