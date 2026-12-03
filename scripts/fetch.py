#!/usr/bin/env python3
"""Fetch the live figures the profile image shows into data/profile.json.

Needs a token (GitHub Actions provides GITHUB_TOKEN; locally:
GITHUB_TOKEN=$(gh auth token) python3 scripts/fetch.py).
"""
import datetime as dt
import json
import os
import urllib.request

USER = "brann-dev"
QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    repositories(ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false, first: 100) {
      totalCount
      nodes { name stargazerCount primaryLanguage { name } }
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def main():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}",
                 "User-Agent": "profile-refresh"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if "errors" in body:
        raise SystemExit(body["errors"])
    u = body["data"]["user"]
    cal = u["contributionsCollection"]["contributionCalendar"]
    weeks = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    repos = u["repositories"]
    out = {
        "fetched": dt.date.today().isoformat(),
        "since": u["createdAt"][:4],
        "followers": u["followers"]["totalCount"],
        "public_repos": repos["totalCount"],
        "stars": sum(n["stargazerCount"] for n in repos["nodes"]),
        "contributions": cal["totalContributions"],
        "weeks": weeks,
        "repos": {
            n["name"]: {"stars": n["stargazerCount"],
                        "language": (n["primaryLanguage"] or {}).get("name")}
            for n in repos["nodes"]
        },
    }
    os.makedirs("data", exist_ok=True)
    with open("data/profile.json", "w") as f:
        json.dump(out, f, indent=1)
    print(f"{out['stars']} stars, {out['contributions']} contributions, {len(weeks)} weeks")


if __name__ == "__main__":
    main()
