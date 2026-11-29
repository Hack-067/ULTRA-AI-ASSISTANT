import requests


def analyze(owner, repo):
    """Return basic public repository statistics."""
    if not owner or not repo or "/" in owner or "/" in repo:
        raise ValueError("owner and repo must be non-empty GitHub path names")

    url = f"https://api.github.com/repos/{owner}/{repo}"
    response = requests.get(
        url,
        headers={"Accept": "application/vnd.github+json"},
        timeout=10,
    )
    response.raise_for_status()
    data = response.json()
    return {
        "name": data.get("full_name") or data.get("name"),
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
    }
