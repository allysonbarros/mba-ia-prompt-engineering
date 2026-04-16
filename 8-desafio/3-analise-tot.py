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

# Branch 1: Security analysis
security_prompt = f"""You are a senior application security engineer specializing in Python.

Analyze the following code EXCLUSIVELY from a security perspective.
Focus on:
- SQL injection vulnerabilities
- Path traversal attacks
- Code injection (eval, exec)
- Authentication weaknesses
- Information leakage
- Input validation gaps

For each vulnerability found, provide:
- Vulnerability name
- Affected function/line
- Risk level (critical, high, medium, low)
- Attack scenario (how could an attacker exploit this)
- Recommended fix

Code:
```python
{SAMPLE_CODE}
```

Security Analysis:
"""

# Branch 2: Performance analysis
performance_prompt = f"""You are a senior performance engineer specializing in Python optimization.

Analyze the following code EXCLUSIVELY from a performance perspective.
Focus on:
- Algorithmic complexity issues
- Memory inefficiencies
- Resource management (connections, file handles)
- String concatenation patterns
- Unnecessary iterations
- Caching opportunities

For each issue found, provide:
- Issue description
- Affected function/line
- Performance impact (high, medium, low)
- Explanation of why it's inefficient
- Optimized alternative

Code:
```python
{SAMPLE_CODE}
```

Performance Analysis:
"""

# Branch 3: Maintainability analysis
maintainability_prompt = f"""You are a senior software architect specializing in code quality and maintainability.

Analyze the following code EXCLUSIVELY from a maintainability perspective.
Focus on:
- Code readability and clarity
- Error handling patterns
- Use of Python idioms and best practices
- Code duplication
- Separation of concerns
- Type safety and documentation
- Bare except clauses

For each issue found, provide:
- Issue description
- Affected function/line
- Impact on maintainability (high, medium, low)
- Explanation of why it hurts maintainability
- Recommended improvement

Code:
```python
{SAMPLE_CODE}
```

Maintainability Analysis:
"""

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Execute Branch 1: Security
print("=" * 60)
print("BRANCH 1: Security Analysis")
print("=" * 60)
response_security = llm.invoke(security_prompt)
print_llm_result(security_prompt, response_security)

# Execute Branch 2: Performance
print("\n" + "=" * 60)
print("BRANCH 2: Performance Analysis")
print("=" * 60)
response_performance = llm.invoke(performance_prompt)
print_llm_result(performance_prompt, response_performance)

# Execute Branch 3: Maintainability
print("\n" + "=" * 60)
print("BRANCH 3: Maintainability Analysis")
print("=" * 60)
response_maintainability = llm.invoke(maintainability_prompt)
print_llm_result(maintainability_prompt, response_maintainability)

# Synthesis: Consolidate all branches into a final review
synthesis_prompt = f"""You are a principal software engineer conducting a comprehensive code review.

Three specialist reviewers have analyzed the same code from different perspectives.
Synthesize their findings into a single, consolidated review.

## Security Analysis
{response_security.content}

## Performance Analysis
{response_performance.content}

## Maintainability Analysis
{response_maintainability.content}

---

Create a consolidated review that:
1. Merges overlapping findings (avoid duplicates)
2. Prioritizes issues by overall impact (considering security, performance, and maintainability together)
3. Groups findings into: Critical (must fix), Important (should fix), Nice-to-have (consider fixing)
4. Provides a final summary with the top 3 action items

Consolidated Review:
"""

print("\n" + "=" * 60)
print("SYNTHESIS: Consolidated Review")
print("=" * 60)
response_synthesis = llm.invoke(synthesis_prompt)
print_llm_result(synthesis_prompt, response_synthesis)
