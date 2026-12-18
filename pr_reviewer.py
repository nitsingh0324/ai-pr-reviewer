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
    return res.text[:15000]

def review_with_gemini(diff_text):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
    prompt = (
        "You are a senior software engineer and security auditor.\n"
        "Review the following GitHub Pull Request diff carefully and provide a concise, structured review in Markdown:\n\n"
        "1. **Security Risks** (hardcoded secrets, API keys, injection risks, etc.)\n"
        "2. **Bugs & Logic Issues**\n"
        "3. **Performance & Clean Code Tips**\n\n"
        "If everything looks clean, mention that briefly.\n\n"
        "Diff:\n" + diff_text
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    res = requests.post(url, json=payload)
    res.raise_for_status()
    data = res.json()
    return data["candidates"][0]["content"]["parts"][0]["text"]

def post_comment(body):
    url = f"https://api.github.com/repos/{REPO}/issues/{PR_NUMBER}/comments"
    res = requests.post(url, headers=headers, json={"body": body})
    res.raise_for_status()

if __name__ == "__main__":
    diff = get_pr_diff()
    if not diff.strip():
        print("No diff found.")
        exit(0)
    review = review_with_gemini(diff)
    comment_body = f"### Automated AI Code Review & Security Audit\n\n{review}"
    post_comment(comment_body)
    print("Review posted successfully!")
    
