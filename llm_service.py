import os
import json

import requests

API_KEY = os.getenv("NEBIUS_API_KEY")

LLM_URL = "https://api.tokenfactory.nebius.com/v1/chat/completions"

MODEL = "meta-llama/Meta-Llama-3.1-8B-Instruct-fast"


def build_prompt(context):

    languages = ", ".join(context["languages"])
    frameworks = ", ".join(context["frameworks"])

    structure = "\n".join(context["structure"])

    files = []

    for name, content in context["files"].items():
        files.append(f"\nFILE: {name}\n{content}")

    file_text = "\n".join(files)

    prompt = f"""
Analyze this GitHub repository and generate a short JSON summary.

Languages:
{languages}

Frameworks:
{frameworks}

Directory structure:
{structure}

Files:
{file_text}

Return JSON in this format:

{{
  "summary": "...",
  "technologies": ["..."],
  "structure": "..."
}}
"""

    return prompt


def generate_summary(context):

    prompt = build_prompt(context)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.2
    }

    r = requests.post(LLM_URL, headers=headers, json=payload)

    r.raise_for_status()

    text = r.json()["choices"][0]["message"]["content"]

    parsed = safe_json_parse(text)

    if parsed:
        return parsed

    return {
        "summary": text,
        "technologies": [],
        "structure": ""
    }

def safe_json_parse(text):

    try:
        return json.loads(text)

    except:

        start = text.find("{")
        end = text.rfind("}")

        if start != -1 and end != -1:
            try:
                return json.loads(text[start:end+1])
            except:
                pass

    return None