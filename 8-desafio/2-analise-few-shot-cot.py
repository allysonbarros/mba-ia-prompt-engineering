from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from utils import print_llm_result

load_dotenv()

# Sample code with intentional bugs and security issues for analysis
SAMPLE_CODE = '''
import sqlite3
import os

def get_user(user_id):
    conn = sqlite3.connect('users.db')
    query = f"SELECT * FROM users WHERE id = {user_id}"
    result = conn.execute(query)
    user = result.fetchone()
    conn.close()
    return user

def save_file(filename, content):
    path = "/uploads/" + filename
    with open(path, 'w') as f:
        f.write(content)
    return path

def process_data(data):
    result = []
    for i in range(len(data)):
        if data[i] != None:
            result.append(data[i].strip())
    return result

def authenticate(username, password):
    conn = sqlite3.connect('users.db')
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    result = conn.execute(query)
    user = result.fetchone()
    if user:
        return {"authenticated": True, "token": os.urandom(16).hex()}
    return {"authenticated": False, "error": f"Failed login for {username}"}

class DataProcessor:
    def __init__(self):
        self.cache = {}

    def process(self, items):
        output = ""
        for item in items:
            try:
                output += str(item) + ","
            except:
                pass
        return output

    def get_cached(self, key):
        return eval(self.cache.get(key, "None"))
'''

# Few-shot examples for structured code review
FEW_SHOT_EXAMPLE_1 = '''
Code:
```python
def delete_user(user_id):
    db = sqlite3.connect("app.db")
    db.execute(f"DELETE FROM users WHERE id = {user_id}")
    db.commit()
```

Review:
{"findings": [{"type": "security", "line": 3, "description": "SQL injection vulnerability via f-string interpolation of user_id directly into query", "severity": "critical"}, {"type": "bug", "line": 2, "description": "Database connection is never closed, leading to resource leak", "severity": "warning"}, {"type": "style", "line": 1, "description": "Function lacks input validation for user_id parameter", "severity": "info"}], "summary": "Critical SQL injection vulnerability found. Connection resource management needs improvement."}
'''

FEW_SHOT_EXAMPLE_2 = '''
Code:
```python
def read_config(path):
    with open(path) as f:
        return eval(f.read())
```

Review:
{"findings": [{"type": "security", "line": 3, "description": "Use of eval() on file contents allows arbitrary code execution if file is tampered with", "severity": "critical"}, {"type": "bug", "line": 2, "description": "No error handling for FileNotFoundError or malformed file content", "severity": "warning"}, {"type": "style", "line": 1, "description": "No type hints on function signature", "severity": "info"}], "summary": "Critical security issue with eval(). Use json.load() or yaml.safe_load() instead. Add error handling for robustness."}
'''

# --- Approach A: Few-shot only ---
few_shot_prompt = f"""You are a code reviewer. Analyze Python code and return findings in JSON format.

Here are examples of how to review code:

Example 1:
{FEW_SHOT_EXAMPLE_1}

Example 2:
{FEW_SHOT_EXAMPLE_2}

Now review the following code in the same JSON format:

Code:
```python
{SAMPLE_CODE}
```

Review:
"""

# --- Approach B: Chain of Thought only ---
cot_prompt = f"""You are a code reviewer. Analyze the following Python code.

Think step by step:
1. First, read through the entire code and identify each function/class
2. For each function, analyze: What does it do? What inputs does it take? Are there any security risks?
3. Check for common vulnerability patterns: SQL injection, path traversal, eval usage, bare excepts
4. Check for code quality: proper comparison operators, resource management, error handling
5. Classify each finding by type (security, bug, performance, style) and severity (critical, warning, info)
6. After your step-by-step analysis, provide the final output in JSON format:
   {{"findings": [{{"type": "...", "line": N, "description": "...", "severity": "..."}}], "summary": "..."}}

Code:
```python
{SAMPLE_CODE}
```

Step-by-step analysis:
"""

# --- Approach C: Few-shot + CoT combined ---
few_shot_cot_prompt = f"""You are a code reviewer. Analyze Python code step by step, then return findings in JSON format.

Here are examples of thorough code reviews:

Example 1:
{FEW_SHOT_EXAMPLE_1}

Example 2:
{FEW_SHOT_EXAMPLE_2}

Now review the following code. Think step by step:
1. First, read through the entire code and identify each function/class
2. For each function, analyze: What does it do? What inputs does it take? Are there any security risks?
3. Check for common vulnerability patterns: SQL injection, path traversal, eval usage, bare excepts
4. Check for code quality: proper comparison operators, resource management, error handling
5. Classify each finding by type and severity
6. After your reasoning, provide the final JSON output matching the example format:
   {{"findings": [{{"type": "...", "line": N, "description": "...", "severity": "..."}}], "summary": "..."}}

Code:
```python
{SAMPLE_CODE}
```

Step-by-step analysis:
"""

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Execute approach A: Few-shot only
print("=" * 60)
print("APPROACH A: Few-shot only")
print("=" * 60)
response_a = llm.invoke(few_shot_prompt)
print_llm_result(few_shot_prompt, response_a)

# Execute approach B: CoT only
print("\n" + "=" * 60)
print("APPROACH B: Chain of Thought only")
print("=" * 60)
response_b = llm.invoke(cot_prompt)
print_llm_result(cot_prompt, response_b)

# Execute approach C: Few-shot + CoT
print("\n" + "=" * 60)
print("APPROACH C: Few-shot + Chain of Thought combined")
print("=" * 60)
response_c = llm.invoke(few_shot_cot_prompt)
print_llm_result(few_shot_cot_prompt, response_c)

# Summary comparison
print("\n" + "=" * 60)
print("COMPARISON SUMMARY")
print("=" * 60)
usage_a = response_a.response_metadata['token_usage']
usage_b = response_b.response_metadata['token_usage']
usage_c = response_c.response_metadata['token_usage']
print(f"Few-shot only  - Output tokens: {usage_a['completion_tokens']}")
print(f"CoT only       - Output tokens: {usage_b['completion_tokens']}")
print(f"Few-shot + CoT - Output tokens: {usage_c['completion_tokens']}")
print("\nThe combined approach typically produces the most thorough analysis,")
print("leveraging examples for format consistency and CoT for deeper reasoning.")
