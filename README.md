# GitHub Repository Summarizer API

This is a small API service that takes a public GitHub repository URL and returns a short summary of the project. The response includes what the project does, the main technologies used, and a brief description of the repository structure.

The service fetches a limited amount of repository information from the GitHub API and sends that context to an LLM to generate the summary.

---

## Requirements

* Python 3.10+
* Nebius API key

---

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Set your API key:

```bash
export NEBIUS_API_KEY=your_api_key
```

---

## Run the Server

```bash
uvicorn app:app --reload
```

Server will start at:

```
http://localhost:8000
```

---

## API Endpoint

### POST `/summarize`

Example request:

```bash
curl -X POST http://localhost:8000/summarize \
  -H "Content-Type: application/json" \
  -d '{"github_url":"https://github.com/psf/requests"}'
```

Example response:

```json
{
  "summary": "Requests is a Python library for making HTTP requests.",
  "technologies": ["Python", "urllib3", "certifi"],
  "structure": "The repository follows a typical Python package layout with source code and tests organized in separate directories."
}
```

---

## Model

The service uses **Meta-Llama-3-70B-Instruct via Nebius Token Factory**. The model works well for reasoning about code and repository structures.

---

## Repository Processing Strategy

Repositories can be large, so the service only sends a small amount of information to the LLM.

**Repository structure**
The directory tree is fetched from the GitHub API. Only the first ~200 paths are included to give the model an idea of the project layout.

**Important files**
The service prioritizes a few files that usually describe a project:

* README.md
* requirements.txt
* pyproject.toml
* package.json
* Dockerfile

**Filtering**
Some files are skipped because they add noise or are too large, for example:

* `node_modules/`
* `build/` or `dist/`
* binary files (images, executables)
* lock files

Large files are truncated to keep the prompt within the LLM context limit.

---

## Error Handling

The API returns an error response for cases like:

* invalid GitHub URL
* inaccessible repositories
* GitHub API errors
* LLM API failures

```json
{
  "status": "error",
  "message": "Description of what went wrong"
}
```