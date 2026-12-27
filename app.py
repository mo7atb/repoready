
import re
import requests
import streamlit as st

st.set_page_config(
    page_title="RepoReady",
    page_icon="🚀",
    layout="wide"
)

API = "https://api.github.com"

st.title("🚀 RepoReady")
st.subheader("Open Source Repository Analyzer")
st.write("Analyze any public GitHub repository and discover how to improve it.")

repo_url = st.text_input(
    "GitHub Repository URL",
    placeholder="https://github.com/owner/repository"
)

def analyze_repository(url):
    match = re.match(
        r"^https?://github\.com/([^/\s]+)/([^/\s#?]+)",
        url.strip().rstrip("/")
    )

    if not match:
        st.error("Please enter a valid GitHub repository URL.")
        return

    owner, repo = match.groups()
    repo = repo.removesuffix(".git")

    headers = {"Accept": "application/vnd.github+json"}

    try:
        response = requests.get(
            f"{API}/repos/{owner}/{repo}",
            headers=headers,
            timeout=20
        )

        if response.status_code == 404:
            st.error("Repository not found or not public.")
            return

        response.raise_for_status()
        data = response.json()

        st.success("Repository analyzed successfully!")

        st.header(data["full_name"])
        st.write(data.get("description") or "No description available.")

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("⭐ Stars", data["stargazers_count"])
        col2.metric("🍴 Forks", data["forks_count"])
        col3.metric("🐛 Open Issues", data["open_issues_count"])
        col4.metric("📦 Size", f'{data["size"]} KB')

        st.divider()
        st.header("📋 Repository Quality Checklist")

        checks = {
            "Project description": bool(data.get("description")),
            "README file": False,
            "Open Source license": bool(data.get("license")),
            "Project topics": bool(data.get("topics")),
            "Homepage link": bool(data.get("homepage"))
        }

        readme = requests.get(
            f"{API}/repos/{owner}/{repo}/readme",
            headers=headers,
            timeout=20
        )

        checks["README file"] = readme.status_code == 200

        score = sum(checks.values())

        st.metric("Readiness Score", f"{score}/5")
        st.progress(score / 5)

        for name, passed in checks.items():
            if passed:
                st.success(f"✅ {name}")
            else:
                st.warning(f"⚠️ Missing: {name}")

        st.divider()
        st.header("📊 Project Information")

        st.write(f'**Owner:** {data["owner"]["login"]}')
        st.write(f'**Main Language:** {data.get("language") or "Not specified"}')
        st.write(f'**License:** {data["license"]["spdx_id"] if data.get("license") else "Not specified"}')
        st.write(f'**Default Branch:** {data["default_branch"]}')
        st.write(f'**GitHub URL:** {data["html_url"]}')
        st.write(f'**Last Update:** {data["updated_at"][:10]}')
        st.write("**Topics:** " + ", ".join(data.get("topics", [])))

        st.divider()
        st.caption("RepoReady | Open Source Repository Analyzer")

    except requests.exceptions.RequestException as error:
        st.error(f"GitHub API error: {error}")

if st.button("🔍 Analyze Repository", type="primary"):
    if repo_url.strip():
        analyze_repository(repo_url)
    else:
        st.warning("Please enter a GitHub repository URL.")
