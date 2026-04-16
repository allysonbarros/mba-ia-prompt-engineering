import yaml
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

load_dotenv()

# Base directory for prompts
PROMPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts")

console = Console()

# Code samples for evaluation
CODE_SAMPLES = [
    {
        "name": "Sample 1: Database and Auth Functions",
        "code": '''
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
''',
    },
    {
        "name": "Sample 2: Command Execution and Logging",
        "code": '''
import json
import subprocess

def run_command(user_input):
    result = subprocess.run(user_input, shell=True, capture_output=True)
    return result.stdout.decode()

def parse_json(raw_data):
    data = json.loads(raw_data)
    return data["name"] + " - " + data["email"]

def write_log(message):
    with open("/var/log/app.log", "a") as f:
        f.write(message + "\\n")
''',
    },
    {
        "name": "Sample 3: Pickle and HTTP Requests",
        "code": '''
import pickle
import requests

def load_model(path):
    with open(path, "rb") as f:
        return pickle.load(f)

def fetch_data(url):
    response = requests.get(url, verify=False)
    return response.json()

def format_items(items):
    result = ""
    for i in range(len(items)):
        result = result + str(items[i]) + ", "
    return result[:-2]
''',
    },
]


def load_prompt_template(version):
    """Load a prompt template from YAML for the given version"""
    registry_path = os.path.join(PROMPTS_DIR, "registry.yaml")
    with open(registry_path, "r") as f:
        registry = yaml.safe_load(f)

    version_config = registry["agents"]["code-reviewer"]["versions"][version]
    prompt_path = os.path.join(PROMPTS_DIR, version_config["path"])

    with open(prompt_path, "r") as f:
        prompt_data = yaml.safe_load(f)

    return PromptTemplate(
        input_variables=prompt_data["input_variables"],
        template=prompt_data["template"],
    )


# LLM-as-Judge prompt for pairwise comparison
JUDGE_PROMPT = """You are an expert judge evaluating two code review outputs.

You will be given:
- The original code that was reviewed
- Review A: output from Prompt Version 1 (basic review)
- Review B: output from Prompt Version 2 (security-focused review)

Evaluate which review is BETTER based on these criteria:
1. **Completeness**: Does it identify all significant issues?
2. **Accuracy**: Are the identified issues real and correctly described?
3. **Actionability**: Are the suggestions practical and specific enough to act on?
4. **Security depth**: Does it catch security vulnerabilities with enough detail?
5. **Clarity**: Is the output well-structured and easy to understand?

Think step by step about each criterion, then declare a winner.

Original code:
```python
{code}
```

Review A (v1 - Basic):
{review_a}

Review B (v2 - Security-focused):
{review_b}

Evaluation:
First, analyze each criterion (1-5) comparing both reviews.
Then provide your verdict in exactly this format on the last line:
WINNER: A or WINNER: B or WINNER: TIE

Your evaluation:
"""

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Load prompt templates
prompt_v1 = load_prompt_template("v1")
prompt_v2 = load_prompt_template("v2")

# Collect results
results = []
v1_wins = 0
v2_wins = 0
ties = 0

print("=" * 60)
print("PAIRWISE EVALUATION: Prompt v1 vs v2")
print("=" * 60)

for i, sample in enumerate(CODE_SAMPLES):
    print(f"\n{'=' * 60}")
    print(f"Evaluating: {sample['name']}")
    print(f"{'=' * 60}")

    # Generate reviews from both versions
    formatted_v1 = prompt_v1.format(code=sample["code"])
    formatted_v2 = prompt_v2.format(code=sample["code"])

    response_v1 = llm.invoke(formatted_v1)
    response_v2 = llm.invoke(formatted_v2)

    print(f"\nV1 output length: {len(response_v1.content)} chars")
    print(f"V2 output length: {len(response_v2.content)} chars")

    # Judge the outputs
    judge_input = JUDGE_PROMPT.format(
        code=sample["code"],
        review_a=response_v1.content,
        review_b=response_v2.content,
    )
    judge_response = llm.invoke(judge_input)
    judge_text = judge_response.content

    # Parse winner
    winner = "TIE"
    for line in judge_text.strip().split("\n"):
        line_upper = line.strip().upper()
        if "WINNER:" in line_upper:
            if "WINNER: A" in line_upper:
                winner = "v1"
                v1_wins += 1
            elif "WINNER: B" in line_upper:
                winner = "v2"
                v2_wins += 1
            else:
                winner = "TIE"
                ties += 1
            break

    results.append({
        "sample": sample["name"],
        "winner": winner,
        "reasoning": judge_text,
    })

    print(f"Winner: {winner}")
    print(f"\nJudge reasoning:\n{judge_text}")

# Print summary table
print("\n" + "=" * 60)
print("EVALUATION RESULTS SUMMARY")
print("=" * 60)

table = Table(title="Pairwise Comparison: v1 (Basic) vs v2 (Security-focused)")
table.add_column("Code Sample", style="cyan")
table.add_column("Winner", style="bold green")

for r in results:
    table.add_row(r["sample"], r["winner"])

console.print(table)

total = len(CODE_SAMPLES)
print(f"\nWin Rate:")
print(f"  v1 (Basic):            {v1_wins}/{total} ({v1_wins/total*100:.1f}%)")
print(f"  v2 (Security-focused): {v2_wins}/{total} ({v2_wins/total*100:.1f}%)")
print(f"  Ties:                  {ties}/{total} ({ties/total*100:.1f}%)")

if v2_wins > v1_wins:
    print("\nConclusion: The security-focused prompt (v2) produces better reviews overall.")
elif v1_wins > v2_wins:
    print("\nConclusion: The basic prompt (v1) performs surprisingly well against the enhanced version.")
else:
    print("\nConclusion: Both prompt versions perform similarly across the test samples.")
