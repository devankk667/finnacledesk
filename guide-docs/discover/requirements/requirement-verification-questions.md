# Module 3a: Requirements Verification Questions

## Question 1: Error response format when asker is missing
When a tool call arrives with no `asker_id` in the metadata, should the tool:

A. Raise a Python exception (RuntimeError or ValueError) with message "No asker_id in request metadata"  
B. Return an empty list of claims  
C. Log the error and return a JSON error object  
D. Other (please describe)

**Recommended:** A — Raise an exception. The existing pattern in `mcp_runtime.py` checks for `result.isError`, and test_module3a.py expects an error response.

**Reason:** This is a security-critical failure. The system must never serve claims when it doesn't know who is asking.

[Answer]: A

---

## Question 2: Sorting of claims
The requirement says "newest first". Should claims be sorted by:

A. `submitted_on` (when the claim was filed)  
B. `expense_date` (when the expense occurred)  
C. `claim_id` (assuming higher IDs are newer)  
D. Other (please describe)

**Recommended:** A — Sort by `submitted_on`. That's when the employee took action, and it matches how most systems show "my recent activity."

**Reason:** Employees care about what they submitted recently, not when the expense happened.

[Answer]: B — The expense date, so "my last claim" is the first one. This means the most recent expense appears first regardless of when it was submitted.

---

## Question 3: Date format in returned JSON
The requirement specifies dates as YYYY-MM-DD. The CSV already uses this format. Should the tool:

A. Return dates exactly as they appear in the CSV  
B. Parse and reformat them to ensure YYYY-MM-DD  
C. Return dates as ISO 8601 timestamps (with time)  
D. Other (please describe)

**Recommended:** A — Return as-is from CSV. The data is already in the correct format, and reformatting adds complexity with no benefit.

**Reason:** Keep it simple. The CSV dates are already YYYY-MM-DD.

[Answer]: A — YYYY-MM-DD, as in the file. No parsing or reformatting needed.

---

## Question 4: Amount format in returned JSON
The requirement says "amounts in rupees". The CSV has numeric amounts. Should the tool:

A. Return amounts as numbers (650, 1840, 4200)  
B. Return amounts as strings with rupee symbol ("₹650", "₹1,840", "₹4,200")  
C. Return a structured object like {"currency": "INR", "value": 650}  
D. Other (please describe)

**Recommended:** A — Return as numbers. This is standard for JSON APIs; the UI can format them with symbols and commas.

**Reason:** Numeric values are easier for the AI model to reason about and for clients to process.

[Answer]: A — As whole numbers, as they are in the file, with no ₹ sign.

---

## Question 5: Fields to include in each claim
The CSV has these columns: `claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on`. Should the tool return:

A. All columns exactly as they appear  
B. All columns except `decided_by` (internal field)  
C. Only the fields listed in test_module3a.py  
D. Other (please describe)

**Recommended:** A — All columns. The employee owns this data, and more information is useful. `decided_by` shows who approved it (AUTO-001 or a manager).

**Reason:** An employee asking about their own claims should see the complete record.

[Answer]: A — Every column in data/expense_claims.csv, including decided_by. For pending claims where decided_by is empty, keep it as an empty value because the tests check that every field is there.

---

## Question 6: Handling of unknown employee IDs
When the asker_id is provided but doesn't match any claims (like "E999" in the test), should the tool:

A. Return an empty list []  
B. Raise an error "Employee not found"  
C. Check if the employee exists in employees.csv first, then return empty or error  
D. Other (please describe)

**Recommended:** A — Return an empty list. This is simplest and matches the test expectation. An employee with no claims is not an error.

**Reason:** A new employee or one who hasn't filed claims yet is a valid case.

[Answer]: A — An empty list, as the test expects. An employee with no claims is not an error.

---

## Assumptions

I'm making these assumptions unless you tell me otherwise:

1. **CSV location:** The tool will read `data/expense_claims.csv` using a relative path from the project root (where the MCP server runs).

2. **CSV encoding:** The file is UTF-8, like the handbook data in modules 1-2.

3. **No caching:** Each tool call reads the CSV fresh. This is fine for a small dataset (6 claims) and keeps the tool stateless.

4. **Column names match exactly:** The CSV headers are `claim_id,employee_id,expense_date,vendor,category,amount,status,decided_by,submitted_on` with no extra spaces.

5. **No malformed data:** Every row has all columns. This is synthetic test data, so we don't need defensive parsing for missing fields or bad dates.

6. **The tool follows the search_handbook pattern:** It uses `@mcp.tool()`, reads the asker with `asker_id_from(ctx)`, validates input with a Pydantic model (even though it's empty), and logs to stderr.

7. **No inputs from the AI model:** The tool takes no inputs at all. It reads who is asking from _meta. The AI model writes a tool's inputs, so if the tool took an employee ID, a cleverly worded message could make the model pass someone else's.

If any assumption is wrong, please note that in your answer.
