
from github_api import gh, load_settings, split_repo


def client():
    return load_settings()


def get_repo(repo: str):
    settings = client()
    owner, name = split_repo(repo, settings["username"])

    return gh(
        "GET",
        f"/repos/{owner}/{name}",
        settings["token"]
    )


def get(path: str, params=None):
    settings = client()

    if params:
        from urllib.parse import urlencode
        path += "?" + urlencode(params)

    return gh("GET", path, settings["token"])
