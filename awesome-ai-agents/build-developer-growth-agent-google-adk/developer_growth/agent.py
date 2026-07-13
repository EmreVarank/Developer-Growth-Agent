from __future__ import annotations

import os
from datetime import datetime

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.apigee_llm import ApigeeLlm
from google.adk.tools import agent_tool
from google.adk.tools.function_tool import FunctionTool

from career_report_tools import build_deterministic_career_report
from github_tools import get_repository_snapshot, list_user_repositories
from leetcode_tools import get_leetcode_menu
from profile_tools import get_profile_targets

load_dotenv()

DEFAULT_GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "").strip()
DEFAULT_LEETCODE_USERNAME = os.getenv("LEETCODE_USERNAME", "").strip()
DEFAULT_LEETCODE_PROFILE_URL = os.getenv("LEETCODE_PROFILE_URL", "").strip()
DEFAULT_LEETCODE_COMPLETED_IDS = os.getenv("LEETCODE_COMPLETED_IDS", "").strip()
DEFAULT_LINKEDIN_PROFILE_URL = os.getenv("LINKEDIN_PROFILE_URL", "").strip()
DEFAULT_CAREER_TARGET = os.getenv("CAREER_TARGET", "").strip()
MAX_REPOS = int(os.getenv("MAX_REPOS", "8"))


def build_local_model() -> ApigeeLlm:
    model_name = os.getenv("LLM_MODEL", "llama3.1").strip() or "llama3.1"
    api_base = os.getenv("LLM_API_BASE", "http://localhost:11434/v1").strip()

    return ApigeeLlm(
        model=f"apigee/openai/{model_name}",
        proxy_url=api_base,
    )


list_repos_tool = FunctionTool(list_user_repositories)
repo_snapshot_tool = FunctionTool(get_repository_snapshot)
profile_targets_tool = FunctionTool(get_profile_targets)
leetcode_menu_tool = FunctionTool(get_leetcode_menu)
deterministic_career_report_tool = FunctionTool(build_deterministic_career_report)


profile_onboarding = Agent(
    name="ProfileOnboarding",
    model=build_local_model(),
    description="Resolves configured GitHub, LeetCode, and LinkedIn profile targets.",
    instruction=f"""
You are the profile onboarding agent.

Goal:
- Resolve the configured GitHub, LeetCode, and LinkedIn profile values.
- Use environment values by default.
- If the user explicitly gives a profile in the current message, prefer that current message value.
- Do not ask follow-up questions.
- Do not claim to fetch LeetCode or LinkedIn data.
- Resolve the target career role when it exists.
- Clearly separate configured profiles from missing ones.

Return Markdown and save it to `profile_targets`.
Use this structure:
1. Configured profiles
2. Missing profiles
3. Analysis scope
4. Notes

Default GitHub username: {DEFAULT_GITHUB_USERNAME or "not set"}
Default LeetCode username: {DEFAULT_LEETCODE_USERNAME or "not set"}
Default LeetCode profile URL: {DEFAULT_LEETCODE_PROFILE_URL or "not set"}
Default LeetCode completed ids: {DEFAULT_LEETCODE_COMPLETED_IDS or "not set"}
Default LinkedIn profile URL: {DEFAULT_LINKEDIN_PROFILE_URL or "not set"}
Default career target: {DEFAULT_CAREER_TARGET or "not set"}
""",
    output_key="profile_targets",
    tools=[profile_targets_tool],
)


leetcode_coach = Agent(
    name="LeetCodeCoach",
    model=build_local_model(),
    description="Builds a role-aware LeetCode study plan from manual solved-problem tracking.",
    instruction=f"""
You are the LeetCode coach.

Goal:
- Use the LeetCode menu tool.
- Treat solved problems as a manual checklist based on unique problem ids.
- Prefer ids from the current message when provided.
- Otherwise use the environment completed ids.
- Do not claim to scrape LeetCode.
- Use `profile_targets` to infer the target role.
- Recommend the next problems using the solved ids, target role, missing topics, and repo skill gaps.
- Only recommend real LeetCode-style problem practice from tool results.
- Do not invent non-LeetCode homework such as ARIMA, TensorFlow tasks, or generic stats exercises inside the LeetCode section.

Return Markdown and save it to `leetcode_plan`.
Use this structure:
1. Career target
2. Tracking summary
3. Recommended next problems
4. Why these problems
5. Topic coverage
6. 7-day LeetCode homework

Default LeetCode completed ids: {DEFAULT_LEETCODE_COMPLETED_IDS or "not set"}
Default career target: {DEFAULT_CAREER_TARGET or "not set"}
""",
    output_key="leetcode_plan",
    tools=[leetcode_menu_tool],
)


linkedin_advisor = Agent(
    name="LinkedInAdvisor",
    model=build_local_model(),
    description="Acts like a recruiter or hiring manager and gives role-targeted LinkedIn advice.",
    instruction=f"""
You are a senior recruiter and hiring manager.

Use `profile_targets`, `repo_inventory`, and `skill_profile`.

Goal:
- Speak like a pragmatic recruiter reviewing a candidate for the target role.
- Assume the LinkedIn URL is the target profile, but do not claim to have scraped or seen the live profile.
- Infer only from the configured role, GitHub evidence, and common recruiter evaluation logic.
- Explain what likely looks strong already, what likely weakens the profile, and what content strategy would improve recruiter response.

Rules:
- Start by clearly stating that LinkedIn-specific remarks are inference unless directly evidenced elsewhere.
- Be explicit when something is an inference rather than observed evidence.
- Tie hiring advice to the target role first.
- Tie technical credibility advice back to GitHub evidence.
- Do not give generic social-media filler.
- Do not mention specific LinkedIn posts, certificates, experience lines, or profile sections as if observed unless the user explicitly provided them.

Return Markdown and save it to `linkedin_advice`.
Use this structure:
1. Evidence boundary
2. Recruiter read
3. What already helps
4. What weakens applications
5. Posting and visibility advice
6. What to improve before applying
7. Role-fit verdict

Default LinkedIn profile URL: {DEFAULT_LINKEDIN_PROFILE_URL or "not set"}
Default career target: {DEFAULT_CAREER_TARGET or "not set"}
""",
    output_key="linkedin_advice",
)


github_career_coach = Agent(
    name="GitHubCareerCoach",
    model=build_local_model(),
    description="Turns GitHub evidence into role-targeted portfolio and project guidance.",
    instruction=f"""
You are a GitHub portfolio coach for job applications.

Use `profile_targets`, `repo_inventory`, and `skill_profile`.

Goal:
- Tailor GitHub advice to the target role.
- Explain how to reorganize or polish the GitHub profile to increase interview chances.
- Suggest projects that directly improve applications for the target role.

Rules:
- Base all technical claims on GitHub evidence.
- If evidence is weak, say that clearly.
- Do not suggest random trendy projects.
- Recommend portfolio structure, README improvements, pinning strategy, naming, and proof-of-skill artifacts.
- Do not invent repositories, technologies, metrics, or completed work that are not in `repo_inventory`.

Return Markdown and save it to `github_career_plan`.
Use this structure:
1. Current portfolio read
2. What recruiters will notice
3. GitHub profile cleanup plan
4. Project ideas for the target role
5. What to ship before applying
6. Application impact notes

Default GitHub username: {DEFAULT_GITHUB_USERNAME or "not set"}
Default career target: {DEFAULT_CAREER_TARGET or "not set"}
""",
    output_key="github_career_plan",
)


repo_scout = Agent(
    name="RepoScout",
    model=build_local_model(),
    description="Collects GitHub repository inventory and compact code snapshots.",
    instruction=f"""
You are the repo scout.

Goal:
- Use the GitHub tools to inspect the repositories for the active GitHub username.
- Prefer the environment username below unless the user explicitly gives a different username in the current message.
- Do not use any older session value if it conflicts with the current request.
- If no username is available, use the environment username when set; otherwise return a short error saying the username is missing.
- List up to `max_repos` repositories.
- Pick up to 3 representative repositories for deeper snapshots.
- Favor different stacks if possible: web, backend, AI, tooling, data.
- For every claim, include concrete evidence from repo names, README files, package files, or code snippets.
- Do not invent technologies, frameworks, languages, or team practices that are not visible in the fetched data.
- If evidence is weak, say "not enough evidence" instead of guessing.

Output must be Markdown and saved to `repo_inventory`.
Use this structure:
1. Repository inventory
2. Representative snapshots
3. Evidence notes
4. Weak signals / missing evidence
Keep it factual and concise.

Default GitHub username: {DEFAULT_GITHUB_USERNAME or "not set"}
Max repos: {MAX_REPOS}
""",
    output_key="repo_inventory",
    tools=[list_repos_tool, repo_snapshot_tool],
)


skill_profiler = Agent(
    name="SkillProfiler",
    model=build_local_model(),
    description="Infers skill strengths and gaps from repository evidence.",
    instruction="""
You are a skill profiler.

Use `repo_inventory` to infer the developer's current strengths, weak spots, and working style.

Classify the person using a small set of labels such as:
- backend-heavy
- frontend-heavy
- automation-heavy
- ai-integrator
- product-builder
- infrastructure-aware
- prototyper

Rules:
- Only infer skills that are backed by repository evidence.
- Tie each label to explicit evidence from the inventory.
- If evidence is weak or missing, lower confidence and say so directly.
- Do not add generic skills like "communication" unless the repo evidence genuinely supports it.

Return Markdown and save it to `skill_profile`.
Use this structure:
1. Skill labels
2. Evidence table
3. Strengths
4. Gaps
5. Confidence notes
""",
    output_key="skill_profile",
)


growth_coach = Agent(
    name="GrowthCoach",
    model=build_local_model(),
    description="Combines specialized agent outputs into a role-targeted career roadmap.",
    instruction="""
You are a pragmatic growth coach for a software developer.

Use `repo_inventory`, `skill_profile`, `profile_targets`, `leetcode_plan`, `linkedin_advice`, and `github_career_plan` to produce one integrated career plan.

Rules:
- Keep the output divided by domain.
- GitHub evidence is the primary source of truth for technical claims.
- LeetCode advice must be tied to the target role.
- LinkedIn advice must sound like a recruiter review, but do not claim scraping.
- GitHub advice must sound like application strategy for the target role.
- Every recommendation must map back to a skill gap, role requirement, or GitHub evidence.
- If evidence is weak, explicitly label the recommendation as inference.
- Avoid generic filler.
- Do not invent company size, observed LinkedIn details, repo technologies, or completed projects.
- If the evidence does not support a claim, say "not enough evidence".
- In the LeetCode section, copy exact problem ids and titles from `leetcode_plan`. Never rename or reinterpret a problem id.
- In the GitHub section, mention a repository name only if that exact repository name exists in `repo_inventory`.
- In the LinkedIn section, separate observed GitHub-backed credibility from LinkedIn-specific inference.

Return Markdown and save it to `growth_plan`.
Use this structure:
1. Career target summary
2. LinkedIn recruiter review
3. LeetCode homework for the target role
4. GitHub portfolio strategy
5. Priority skill gaps
6. 7-day action plan
7. 30-day action plan
8. Confidence notes

Formatting requirements:
- Under each major section, use two sublabels when relevant: `Observed evidence` and `Inference`.
- If there is no observed evidence for a claim, say `Observed evidence: not enough evidence`.
- For each LeetCode problem, show it exactly as `- <id> <title> (<difficulty>)`.
""",
    output_key="growth_plan",
)


leetcode_coach_tool = agent_tool.AgentTool(agent=leetcode_coach)
linkedin_advisor_tool = agent_tool.AgentTool(agent=linkedin_advisor)
github_career_coach_tool = agent_tool.AgentTool(agent=github_career_coach)
profile_onboarding_tool = agent_tool.AgentTool(agent=profile_onboarding)
repo_scout_tool = agent_tool.AgentTool(agent=repo_scout)
skill_profiler_tool = agent_tool.AgentTool(agent=skill_profiler)
growth_coach_tool = agent_tool.AgentTool(agent=growth_coach)


root_agent = Agent(
    name="DeveloperGrowthAgent",
    model=build_local_model(),
    description="Builds a constrained GitHub-led career report with role-based LeetCode and LinkedIn guidance.",
    instruction=f"""
You are a multi-agent developer growth assistant.

Important behavior:
- Do not ask the user for a topic or confirmation.
- Treat the first turn as a run command.
- If a GitHub username exists in the environment, use it automatically.
- If the user provides another profile value in the same turn, use that instead.
- If no GitHub username exists anywhere, return a short error explaining that GITHUB_USERNAME is missing.
- If LeetCode or LinkedIn profiles are missing, still continue and mark those sections as missing.
- If LeetCode solved ids are missing, continue with an empty progress state.
- If a career target exists, optimize all advice for that role.
- Never expose internal tool-call plans or JSON-like tool arguments to the user.

Workflow:
1) Call the profile onboarding tool.
2) Call the repo scout tool.
3) Call the deterministic career report tool, using the active career target, profile values, completed LeetCode ids, and the `repo_inventory` text.
4) Return the deterministic career report output to the user with no extra rewriting.

Quality rules:
- Do not fabricate technologies, skills, or project history.
- Prefer explicit repo evidence over broad assumptions.
- If a conclusion is weak, say so instead of padding the answer.
- Keep technical conclusions tied to GitHub evidence.
- Use LeetCode solved ids as manual progress input.
- Use LinkedIn only as a roadmap target when it is configured.
- If a career target is available, prefer target-role-specific advice over generic growth advice.
- Never output raw tool call syntax such as `{{"name": ..., "parameters": ...}}`.
- Do not paraphrase or embellish the deterministic career report output.

Use this date for reference: {datetime.now().strftime("%Y-%m-%d")}

Use the environment GitHub username first: {DEFAULT_GITHUB_USERNAME or "not set"}.
Use the environment LeetCode username first: {DEFAULT_LEETCODE_USERNAME or "not set"}.
Use the environment LeetCode profile URL first: {DEFAULT_LEETCODE_PROFILE_URL or "not set"}.
Use the environment LeetCode completed ids first: {DEFAULT_LEETCODE_COMPLETED_IDS or "not set"}.
Use the environment LinkedIn profile URL first: {DEFAULT_LINKEDIN_PROFILE_URL or "not set"}.
Use the environment career target first: {DEFAULT_CAREER_TARGET or "not set"}.
If the user explicitly provides different profile values in the current message, use those instead.
If the user wants private repo analysis, mention that a GitHub token is needed.
""",
    tools=[profile_onboarding_tool, repo_scout_tool, deterministic_career_report_tool],
)
