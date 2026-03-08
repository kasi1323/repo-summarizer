import requests
from urllib.parse import urlparse


def parse_github_url(url: str):
    """
    Extract owner and repo name from a GitHub URL.
    Example: https://github.com/psf/requests
    """

    parsed = urlparse(url)
    parts = parsed.path.strip("/").split("/")

    if len(parts) < 2:
        raise ValueError(
            "GitHub URL should look like https://github.com/<owner>/<repo>"
        )

    return parts[0], parts[1]


def get_repo_tree(owner, repo):

    url = f"https://api.github.com/repos/{owner}/{repo}/git/trees/HEAD?recursive=1"

    r = requests.get(url)

    if r.status_code != 200:
        raise ValueError("Repository not found or inaccessible")

    return r.json()["tree"]


def get_repo_languages(owner, repo):

    url = f"https://api.github.com/repos/{owner}/{repo}/languages"

    r = requests.get(url)

    if r.status_code != 200:
        return []

    data = r.json()

    languages = sorted(data.items(), key=lambda x: x[1], reverse=True)

    return [l[0] for l in languages]