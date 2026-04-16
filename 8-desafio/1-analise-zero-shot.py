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

# --- Approach 1: Zero-shot without role prompting ---
zero_shot_prompt = f"""Analyze the following Python code and identify any bugs, style issues,
security vulnerabilities, and improvements.

Code:
```python
{SAMPLE_CODE}
```
"""

# --- Approach 2: Zero-shot with role prompting ---
role_prompt = f"""You are a senior code reviewer with 15 years of experience in Python development
and application security. You specialize in identifying security vulnerabilities,
performance bottlenecks, and code quality issues in production codebases.

Analyze the following Python code thoroughly. For each issue found, provide:
- Category (security, bug, performance, style)
- Severity (critical, warning, info)
- Description of the issue
- Suggested fix

Be thorough and systematic in your review.

Code:
```python
{SAMPLE_CODE}
```
"""

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Execute zero-shot without role
print("=" * 60)
print("APPROACH 1: Zero-shot WITHOUT role prompting")
print("=" * 60)
response1 = llm.invoke(zero_shot_prompt)
print_llm_result(zero_shot_prompt, response1)

# Execute zero-shot with role
print("\n" + "=" * 60)
print("APPROACH 2: Zero-shot WITH role prompting")
print("=" * 60)
response2 = llm.invoke(role_prompt)
print_llm_result(role_prompt, response2)

# Summary comparison
print("\n" + "=" * 60)
print("COMPARISON SUMMARY")
print("=" * 60)
usage1 = response1.response_metadata['token_usage']
usage2 = response2.response_metadata['token_usage']
print(f"Without role - Output tokens: {usage1['completion_tokens']}")
print(f"With role    - Output tokens: {usage2['completion_tokens']}")
print(f"Role prompting produced {'more' if usage2['completion_tokens'] > usage1['completion_tokens'] else 'fewer'} tokens, "
      f"suggesting a {'more' if usage2['completion_tokens'] > usage1['completion_tokens'] else 'less'} detailed analysis.")
