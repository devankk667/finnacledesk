# Module 3a: Code Generation Plan

## Steps

### Step 1: Add the empty Pydantic input model
- [x] Create `GetMyExpenseClaimsInput` class that inherits from `BaseModel`
- [x] Leave the class body empty (use `pass`) so it accepts no fields
- [x] This ensures the tool takes no inputs from the AI model

### Step 2: Add the tool function
- [x] Define `get_my_expense_claims` function with `@mcp.tool()` decorator
- [x] The only parameter is `ctx: Context` (no inputs from the model)
- [x] Write a docstring that describes what the tool returns, lists all fields with their formats (dates as YYYY-MM-DD, amounts in rupees), and states it takes no input

### Step 3: Read and validate the asker
- [x] Call `asker_id_from(ctx)` to get who is asking
- [x] If the result is `None`, raise `ValueError` with message "No asker_id in request metadata"
- [x] Log the call with `logger.info()` including the asker_id

### Step 4: Read the CSV file
- [x] Import `csv` module at the top of the file
- [x] Open `data/expense_claims.csv` using `open()` with UTF-8 encoding
- [x] Use `csv.DictReader` to read rows as dictionaries
- [x] Read all rows into a list

### Step 5: Filter claims for the asker
- [x] Filter the list to include only rows where `row["employee_id"]` equals the asker_id
- [x] Store the filtered list

### Step 6: Sort by expense_date descending
- [x] Sort the filtered list by `row["expense_date"]` in descending order (newest first)
- [x] Use `sorted()` with `key=lambda row: row["expense_date"]` and `reverse=True`

### Step 7: Convert amounts to numbers
- [x] For each claim in the sorted list, convert `row["amount"]` from string to int
- [x] Keep all other fields as strings

### Step 8: Return as JSON
- [x] Use `json.dumps()` with `ensure_ascii=False` to serialize the list
- [x] Return the JSON string

### Step 9: Verify the implementation
- [x] Read the code and confirm: no inputs, reads asker with `asker_id_from(ctx)`, sorts by expense_date, returns all columns
- [x] Check that nothing prints to stdout (only logger writes to stderr)
