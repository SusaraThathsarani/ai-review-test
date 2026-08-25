import os
from dotenv import load_dotenv
from openai import OpenAI
from github import Github

load_dotenv()

# Initialize Clients
ai_client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)
gh_client = Github(os.getenv("GITHUB_TOKEN"))

def review_code(diff_text):
    print("Analyzing code diff...")
    
    system_prompt = """
    You are a Senior Software Engineer doing a code review.
    Review the provided git diff. Identify bugs, security flaws, or poor practices.
    Output your response entirely in Markdown format so it looks good on GitHub.
    """
    
    user_prompt = f"Please review this code change:\n\n{diff_text}"

    response = ai_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.3
    )
    return response.choices[0].message.content

def process_pull_request(repo_name, pr_number):
    print(f"Fetching PR #{pr_number} from {repo_name}...")
    
    # 1. Connect to Repo and PR
    repo = gh_client.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    
    # 2. Get the actual code changes (diff)
    diff_text = pr.get_files()[0].patch if pr.get_files().totalCount > 0 else None
    
    if not diff_text:
        print("No code changes found to review.")
        return

    # 3. Send diff to AI for analysis
    ai_review = review_code(diff_text)
    
    # 4. Post the AI's response as a comment on GitHub
    print("Posting review to GitHub...")
    pr.create_issue_comment(f"🤖 **Automated AI Code Review:**\n\n{ai_review}")
    print("Done! Check your GitHub PR.")

if __name__ == "__main__":
    # Reads environment variables provided by GitHub Actions, with local fallbacks
    REPO_NAME = os.getenv("REPO_NAME", "SusaraThathsarani/ai-review-test")
    PR_NUMBER = int(os.getenv("PR_NUMBER", 1))
    
    process_pull_request(REPO_NAME, PR_NUMBER)