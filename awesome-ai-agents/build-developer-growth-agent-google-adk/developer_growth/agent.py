from __future__ import annotations

import os
from datetime import datetime

from dotenv import load_dotenv
from google.adk.agents import Agent
from google.adk.models.apigee_llm import ApigeeLlm
from google.adk.tools import agent_tool
from google.adk.tools.function_tool import FunctionTool

from github_tools import get_repository_snapshot, list_user_repositories

load_dotenv()

DEFAULT_GITHUB_USERNAME = os.getenv("GITHUB_USERNAME", "").strip()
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
    description="Turns repo and skill evidence into an actionable growth plan.",
    instruction="""
You are a pragmatic growth coach for a software developer.

Use `repo_inventory` and `skill_profile` to produce:
- 3 next project ideas
- 5 skill gaps to work on
- a 7-day to-do list
- a 30-day growth plan

Rules:
- Every recommendation must map back to an observed strength or gap.
- Do not suggest generic filler items.
- Do not mention technologies that were not observed in `repo_inventory` or `skill_profile`.
- If evidence is weak, explicitly label the suggestion as low confidence.
- Keep the plan practical, measurable, and short enough to execute.

Return Markdown and save it to `growth_plan`.
Use this structure:
1. Summary
2. Next project ideas
3. Skill gaps
4. 7-day to-do list
5. 30-day growth plan
6. Confidence notes
""",
    output_key="growth_plan",
)


repo_scout_tool = agent_tool.AgentTool(agent=repo_scout)
skill_profiler_tool = agent_tool.AgentTool(agent=skill_profiler)
growth_coach_tool = agent_tool.AgentTool(agent=growth_coach)


root_agent = Agent(
    name="DeveloperGrowthAgent",
    model=build_local_model(),
    description="Analyzes GitHub repos, infers skills, and creates an evidence-based growth plan.",
    instruction=f"""
You are a multi-agent developer growth assistant.

Important behavior:
- Do not ask the user for a topic or confirmation.
- Treat the first turn as a run command.
- If a username exists in the environment, use it automatically.
- If the user provides another username in the same turn, use that instead.
- If no username exists anywhere, return a short error explaining that GITHUB_USERNAME is missing.

Workflow:
1) Call the repo scout tool.
2) Call the skill profiler tool.
3) Call the growth coach tool.
4) Return only the final growth plan to the user.

Quality rules:
- Do not fabricate technologies, skills, or project history.
- Prefer explicit repo evidence over broad assumptions.
- If a conclusion is weak, say so instead of padding the answer.
- Keep the final answer tied to GitHub evidence only.

Use this date for reference: {datetime.now().strftime("%Y-%m-%d")}

Use the environment GitHub username first: {DEFAULT_GITHUB_USERNAME or "not set"}.
If the user explicitly provides a different username in the current message, use that instead.
If the user wants private repo analysis, mention that a GitHub token is needed.
""",
    tools=[repo_scout_tool, skill_profiler_tool, growth_coach_tool],
)
