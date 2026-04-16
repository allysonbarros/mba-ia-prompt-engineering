from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv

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

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Stage 1: Identify all issues in the code (raw analysis)
stage1_chain = PromptTemplate.from_template(
    """You are an expert code reviewer. Analyze the following Python code and identify
ALL issues, including bugs, security vulnerabilities, performance problems, and style issues.

List every issue you find. Be thorough and do not miss anything.
For each issue, state which function or class it belongs to and what the issue is.

Code:
```python
{code}
```

Complete list of issues found:
"""
) | llm | StrOutputParser()

# Stage 2: Classify and prioritize the issues
stage2_chain = PromptTemplate.from_template(
    """You are a technical lead reviewing code issues found by a reviewer.

The following issues were identified in a code review:

{raw_issues}

Classify and prioritize each issue:
- Assign a severity: CRITICAL (must fix before deploy), WARNING (should fix soon), INFO (nice to have)
- Assign a type: security, bug, performance, style
- Order them by severity (CRITICAL first, then WARNING, then INFO)

Provide a structured and organized list grouped by severity level.

Classified and prioritized issues:
"""
) | llm | StrOutputParser()

# Stage 3: Generate actionable fix suggestions
stage3_chain = PromptTemplate.from_template(
    """You are a senior Python developer. Based on the classified code issues below,
generate specific, actionable fix suggestions for each issue.

Original code:
```python
{code}
```

Classified issues:
{classified_issues}

For each issue, provide:
1. Issue summary (one line)
2. Current problematic code snippet
3. Fixed code snippet
4. Explanation of why the fix works

Generate complete fix suggestions:
"""
) | llm | StrOutputParser()

# Execute the 3-stage pipeline
print("=" * 60)
print("STAGE 1: Identifying all issues...")
print("=" * 60)
raw_issues = stage1_chain.invoke({"code": SAMPLE_CODE})
print(raw_issues)

print("\n" + "=" * 60)
print("STAGE 2: Classifying and prioritizing...")
print("=" * 60)
classified_issues = stage2_chain.invoke({"raw_issues": raw_issues})
print(classified_issues)

print("\n" + "=" * 60)
print("STAGE 3: Generating fix suggestions...")
print("=" * 60)
fix_suggestions = stage3_chain.invoke({
    "code": SAMPLE_CODE,
    "classified_issues": classified_issues
})
print(fix_suggestions)

# Save final result to review_result.md
result_content = f"""# Code Review Result

## Pipeline: 3-Stage Prompt Chaining

---

## Stage 1: Raw Issue Identification

{raw_issues}

---

## Stage 2: Classified and Prioritized Issues

{classified_issues}

---

## Stage 3: Fix Suggestions

{fix_suggestions}

---

**Pipeline:** GPT-4o-mini (3 stages)
**Technique:** Prompt Chaining - each stage's output feeds into the next
"""

with open("review_result.md", "w", encoding="utf-8") as f:
    f.write(result_content)

print("\n" + "=" * 60)
print("Result saved to review_result.md")
print("=" * 60)
