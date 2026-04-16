import yaml
import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv
from utils import print_llm_result

load_dotenv()

# Base directory for prompts
PROMPTS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "prompts")

# Code samples for analysis
CODE_SAMPLES = [
    # Sample 1: Main sample with multiple vulnerability types
    '''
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
    # Sample 2: Simple API handler with issues
    '''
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
    # Sample 3: Data processing with issues
    '''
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
]


def load_registry():
    """Load the prompt registry from YAML"""
    registry_path = os.path.join(PROMPTS_DIR, "registry.yaml")
    with open(registry_path, "r") as f:
        return yaml.safe_load(f)


def load_prompt_template(agent_name, version=None):
    """Load a prompt template from YAML, optionally specifying a version"""
    registry = load_registry()
    agent_config = registry["agents"][agent_name]

    if version:
        version_config = agent_config["versions"][version]
        prompt_path = os.path.join(PROMPTS_DIR, version_config["path"])
    else:
        # Use current version
        current = agent_config["current_version"]
        version_config = agent_config["versions"][current]
        prompt_path = os.path.join(PROMPTS_DIR, version_config["path"])

    with open(prompt_path, "r") as f:
        prompt_data = yaml.safe_load(f)

    return PromptTemplate(
        input_variables=prompt_data["input_variables"],
        template=prompt_data["template"],
    )


# Load both prompt versions
print("=" * 60)
print("Loading prompt versions from YAML registry...")
print("=" * 60)

registry = load_registry()
agent_config = registry["agents"]["code-reviewer"]
print(f"Agent: code-reviewer")
print(f"Current version: {agent_config['current_version']}")
print(f"Available versions: {list(agent_config['versions'].keys())}")

prompt_v1 = load_prompt_template("code-reviewer", version="v1")
prompt_v2 = load_prompt_template("code-reviewer", version="v2")

print(f"\nv1 description: {agent_config['versions']['v1']['description']}")
print(f"v2 description: {agent_config['versions']['v2']['description']}")

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

# Run both versions on the first code sample
code_sample = CODE_SAMPLES[0]

print("\n" + "=" * 60)
print("PROMPT V1: Basic Code Review")
print("=" * 60)
formatted_v1 = prompt_v1.format(code=code_sample)
response_v1 = llm.invoke(formatted_v1)
print_llm_result(formatted_v1, response_v1)

print("\n" + "=" * 60)
print("PROMPT V2: Enhanced Review with Security Focus")
print("=" * 60)
formatted_v2 = prompt_v2.format(code=code_sample)
response_v2 = llm.invoke(formatted_v2)
print_llm_result(formatted_v2, response_v2)

# Comparison summary
print("\n" + "=" * 60)
print("VERSION COMPARISON SUMMARY")
print("=" * 60)
usage_v1 = response_v1.response_metadata['token_usage']
usage_v2 = response_v2.response_metadata['token_usage']
print(f"V1 (Basic)    - Input: {usage_v1['prompt_tokens']}, Output: {usage_v1['completion_tokens']}, Total: {usage_v1['total_tokens']}")
print(f"V2 (Enhanced) - Input: {usage_v2['prompt_tokens']}, Output: {usage_v2['completion_tokens']}, Total: {usage_v2['total_tokens']}")
print(f"\nV2 uses {usage_v2['prompt_tokens'] - usage_v1['prompt_tokens']} more input tokens (longer prompt)")
print(f"V2 produces {usage_v2['completion_tokens'] - usage_v1['completion_tokens']} {'more' if usage_v2['completion_tokens'] > usage_v1['completion_tokens'] else 'fewer'} output tokens")
print("\nThe versioned prompt system allows easy A/B testing and iterative improvement.")
