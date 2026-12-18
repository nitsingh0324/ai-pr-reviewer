import os
import requests

GITHUB_TOKEN = os.environ["GITHUB_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
REPO = os.environ["GITHUB_REPOSITORY"]
PR_NUMBER = os.environ["PR_NUMBER"]

headers = {
    "Authorization": f"Bearer {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json",
}

def get_pr_diff():
    diff_headers = headers.copy()
    diff_headers["Accept"] = "application/vnd.github.v3.diff"
    url = f"https://api.github.com/repos/{REPO}/pulls/{PR_NUMBER}"
    res = requests.get(url, headers=diff_headers)
    res.raise_for_status()
    return res.text[:15000]  # Token limit se bachne ke liye cap

def review_with_gemini(diff_text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    prompt = f"""
You are a senior software engineer and security auditor.
Review the following GitHub Pull Request diff carefully and provide a concise, structured review in Markdown:

1. **Security Risks** (hardcoded secrets, API keys, injection risks, etc.)
2. **Bugs & Logic Issues**
3. **Performance & Clean Code Tips**

If everything looks clean, mention that briefly.

Diff:
```diff
{diff_text}
