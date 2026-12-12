"""Collect live numbers for the profile README and write them to a JSON file.

Each module's downloads are the release-asset downloads of its own repository
plus its LSPosed mirror (Xposed-Modules-Repo). Stars are summed the same way.
If a request fails, the previous value in the JSON file is kept, so a bad run
never makes a number drop or vanish.

usage: python3 tools/stats.py assets/stats.json
"""
import json, os, sys, urllib.request, urllib.error

USER = "kvmy666"
MODULES = {
    "duo":        ["kvmy666/duoStatusBar", "Xposed-Modules-Repo/io.github.kvmy666.duostatusbar"],
    "autoexpand": ["kvmy666/-AutoExpandNotifications", "Xposed-Modules-Repo/io.github.kvmy666.autoexpand"],
    "fonts":      ["kvmy666/iosEmojis-Font-module"],
    "gboard":     ["kvmy666/Gboard", "Xposed-Modules-Repo/io.github.kvmy666.gboardplus"],
}
API = "https://api.github.com"

def get(path):
    req = urllib.request.Request(API + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", "Bearer " + tok)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def downloads(repo):
    total, page = 0, 1
    while True:
        rel = get(f"/repos/{repo}/releases?per_page=100&page={page}")
        for r in rel:
            for a in r.get("assets", []):
                total += int(a.get("download_count") or 0)
        if len(rel) < 100:
            return total
        page += 1

def main(path):
    old = {}
    if os.path.exists(path):
        with open(path) as f:
            old = json.load(f)
    out = {"modules": {}}
    for key, repos in MODULES.items():
        prev = old.get("modules", {}).get(key, {})
        try:
            d = sum(downloads(r) for r in repos)
            s = sum(int(get(f"/repos/{r}")["stargazers_count"]) for r in repos)
            out["modules"][key] = {"downloads": d, "stars": s}
        except (urllib.error.URLError, KeyError, ValueError) as e:
            print(f"{key}: keeping previous value ({e})", file=sys.stderr)
            if not prev:
                raise
            out["modules"][key] = prev
    try:
        # The search count depends on the token that asks, so it can come back lower
        # on some runs. Keep the highest count seen so the banner never drops.
        found = int(get(f"/search/commits?q=author:{USER}&per_page=1")["total_count"])
        out["commits"] = max(found, int(old.get("commits", 0)))
    except (urllib.error.URLError, KeyError, ValueError) as e:
        print(f"commits: keeping previous value ({e})", file=sys.stderr)
        out["commits"] = old.get("commits", 0)
    with open(path, "w") as f:
        json.dump(out, f, indent=2)
        f.write("\n")
    print(json.dumps(out))

if __name__ == "__main__":
    main(sys.argv[1])
