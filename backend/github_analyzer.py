import requests


def analyze(owner: str, repo: str) -> dict:
    if not owner.strip() or not repo.strip():
        raise ValueError("Both owner and repository name are required.")
    url = f"https://api.github.com/repos/{owner}/{repo}"
    response = requests.get(url, timeout=10, headers={"Accept": "application/vnd.github+json"})
    response.raise_for_status()
    data = response.json()
    return {
        "name": data.get("full_name"),
        "description": data.get("description"),
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
        "url": data.get("html_url"),
    }
