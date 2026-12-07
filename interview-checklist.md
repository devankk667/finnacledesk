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

The front end communicates with the FastAPI and this calls the ‘handle()’ function in ‘handler.py’. It searches the handbook (chromadb), interacts with Gemini and validates information. In Module 3a, a new tool, ‘private-data’, and within this a function, ‘get_my_expense_claims’, was added to ‘mcp-server/server.py’. This has its own MCP server. For each communication, a new link is formed when the desk accesses ‘mpc_runtime.py’. Information about who has requested data is also passed to the server in the request metadata. By keeping these tools separate to the MCP, the model can effectively relay information and trust in the server is upheld. The agent in ‘agent.answer()’ has a ‘langgraph’ and ‘Stategraph’, which both contain a model tool and validation for 4-call maximum.

Where applicable, the desk applies handbook guidance from that returned by the search. If a rule does apply, and is supported by a handbook rule, this is labelled ‘Found in Notebook’. Simple Python code is used to extract rules so there is no AI influence. Each rule ID is only listed once, irrespective of how many times it appears in search results. Therefore, false rule IDs will never be referenced. Notably, the function ‘found_rule_ids()’ does not return FIN-099. Furthermore, no tokens are saved from AI interactions. Only search results contain rule IDs. Module 6 has 14 auto-run evaluation scenarios within ‘evals/scenarios.yaml’. These are in replay mode and use stored responses. They validate that tasks are completed (all 14 were), there are no hallucinated rule IDs and the system is secure – whereby evidence of requests is sent to managers for examination, however, this is never automatically authorised. Stored Gemini replies are played back in the evaluations therefore ensuring identical results are returned each time, despite there being no Gemini interaction. Evaluations confirm correct behaviour such as RC-01 being authorised by AUTO-001 and RC-10 being sent to a manager for examination.

3

As there is no input for ‘get_my_expense_claims’, the AI is unable to recognise an individuals’ name, even when presented with a complex prompt. Firstly, the desk identifies who has requested information using request metadata. If this is not available then an error is generated stating who should have made the request. An empty input is enforced by a Pydantic model which does not allow for any data entry. Furthermore, the ‘guard.refusal_for()’ function prevents employees querying about other people prior to AI interaction. The agent is also halted following 4 AI calls. The model is confined to reviewing receipt data in line with handbook guidance. All judgements are wholly based on Python code. Ambiguity is escalated to a manager. Neither the agent nor managers are able to assess or overturn a managers’ judgement. This is achieved by: 1) sending highlighted expense claims to humans; 2) signing each link with an HMAC-SHA256 hash using the claim ID, judgement and expiry date. This is validated through hmac.compare_digest. And 3) employing a singular protected UPDATE to enforce ‘first click wins’. The number of rows demonstrates whether or not you clicked first and so avoids a read and write window which could allow double clicking.

4

There are 3 escalating attempts to call Gemini. Should the desk be unable to connect to Gemini, it conveys a polite message stating so.

5

Just handbook guidance and queries are shared with Gemini. All data is fictitious. Although the model is aware of who has requested information, this is always relayed by the system in the _meta section and never from messages or generated by the model. While the model is conscious of expense claims that have been made by the requester, the system continues to supply the model with the ‘asker’s’ details via _meta. Again, the guard prevents members of staff querying about other people and this occurs prior to model interaction.

6

Cosine similarity is applied and the best k search hits are given a 1-dsitance value. The agent, comprising model, tool and 4-call components, is structured as a graph to avoid infinite loops. There is also a guard which recognises staff IDs prior to AI interaction. To control duplicates, previously seen vendor-date combinations from expense claims are collated into a set. This allows for rapid, singular validation. HMAC-SHA256 and compare_digest are used to provide irrefutable and constant time link validation. Finally, a protected UPDATE is used to guarantee an atomic ‘first click wins’ mechanism, utilising row-counting.

7

Gemini’s actual token usage is shown for all replies and handbook guidance is also displayed. Generally, two or three AI calls are made for each message. Firstly, the model evaluates the tools and then provides a response. The 4-call restriction controls the maximum number of AI calls. Module 6 evaluations show that in total, 16 AI calls are made. With 16,752 input and 1,598 output tokens this equates to around $0.0090 at Gemini 3.5 Flash-Lite rates. Median response times for 12 Gemini evaluation scenarios were 3.73 seconds.

Within my replay report, I calculated a figure of $0.0090 for 16 AI calls. Median response times for Gemini scenarios were 3.73 seconds. Please note that these figures relate to historic Gemini use and response times and are not part of the replay process itself.

8

Module 2 has 3 RAG functions – split_into_rules(), search() and found_rule_ids(). Module 3a has the ‘get_my_expense_claims’ tool. Git tags are used to identify modules. One of Kiro’s suggestions was disregarded as it recommended "Authentication required: unable to determine who is asking" for the asker error. However, as the regression testing necessitates the inclusion of the word ‘asker.’, I retained this terminology. Alongside the 3 RAG functions (M2), the claims tool (3a) and the guard and agent (3b), tags have been applied. Again, the asker error text was maintained as the test needs the word ‘asker.’.
