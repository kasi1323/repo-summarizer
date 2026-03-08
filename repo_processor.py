import base64
import requests
from github_utils import parse_github_url, get_repo_tree, get_repo_languages
import json

MAX_FILE_CHARS = 40000
MAX_FILES = 10
MAX_TREE_ITEMS = 200

# These files usually describe the project or dependency stack,
# so they are useful context for the LLM.

IMPORTANT_FILES = [
    "README.md",
    "requirements.txt",
    "pyproject.toml",
    "setup.py",
    "package.json",
    "Dockerfile",
]

IGNORE_DIRS = [
    "node_modules",
    ".git",
    "dist",
    "build",
    "__pycache__",
    ".venv"
]

IGNORE_EXT = [
    ".png", ".jpg", ".jpeg", ".gif",
    ".lock", ".zip", ".exe", ".dll"
]

ENTRY_POINT_FILES = [
    "main.py",
    "app.py",
    "server.py",
    "index.js",
    "server.js",
    "app.js",
    "main.go",
    "Application.java"
]

# TODO: handle GitHub API rate limiting if we start seeing 403 errors
def should_skip(path):

    for d in IGNORE_DIRS:
        if f"/{d}/" in path:
            return True

    for ext in IGNORE_EXT:
        if path.endswith(ext):
            return True

    return False


def get_file(owner, repo, path):

    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"

    r = requests.get(url)

    if r.status_code != 200:
        return None

    data = r.json()

    if data.get("encoding") != "base64":
        return None

    content = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")

    return content[:MAX_FILE_CHARS]


def detect_frameworks(files):

    FRAMEWORKS = {
        "fastapi": "FastAPI",
        "django": "Django",
        "flask": "Flask",
        "react": "React",
        "next": "Next.js",
        "vue": "Vue",
        "express": "Express",
        "spring": "Spring",
        "tensorflow": "TensorFlow",
        "pytorch": "PyTorch",
    }

    detected = set()

    for text in files.values():

        lower = text.lower()

        for key, value in FRAMEWORKS.items():

            if key in lower:
                detected.add(value)

    return list(detected)


def prepare_repository_context(url):

    owner, repo = parse_github_url(url)

    tree = get_repo_tree(owner, repo)

    languages = get_repo_languages(owner, repo)

    entry_points = find_entry_points(tree)

    structure = []
    files = []

    for item in tree:

        path = item["path"]

        structure.append(path)

        if item["type"] != "blob":
            continue

        if should_skip(path):
            continue

        if any(name.lower() in path.lower() for name in IMPORTANT_FILES):
            files.append(path)

    files = files[:MAX_FILES]
    files.extend(entry_points)

    contents = {}

    for f in files:

        text = get_file(owner, repo, f)

        if text:
            contents[f] = text

    frameworks = detect_frameworks(contents)

    technologies = set(languages)

    for name, content in contents.items():

        if name.endswith("requirements.txt"):
            technologies.update(extract_python_dependencies(content))

        if name.endswith("package.json"):
            technologies.update(extract_node_dependencies(content))

    technologies.update(frameworks)

    return {
        "languages": languages,
        "frameworks": frameworks,
        "structure": structure[:MAX_TREE_ITEMS],
        "files": contents,
        "technologies": list(technologies)
    }

def find_entry_points(tree):

    entry_points = []

    for item in tree:

        path = item["path"]

        for entry in ENTRY_POINT_FILES:
            if path.endswith(entry):
                entry_points.append(path)

    return entry_points[:3]

def extract_python_dependencies(text):

    deps = []

    for line in text.splitlines():

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        dep = line.split("==")[0].split(">=")[0]
        deps.append(dep)

    return deps


def extract_node_dependencies(text):

    try:
        data = json.loads(text)

        deps = []

        if "dependencies" in data:
            deps.extend(data["dependencies"].keys())

        if "devDependencies" in data:
            deps.extend(data["devDependencies"].keys())

        return deps

    except:
        return []