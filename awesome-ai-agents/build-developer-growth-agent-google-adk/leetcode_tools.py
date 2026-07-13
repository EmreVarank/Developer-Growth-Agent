from __future__ import annotations

import os
from collections import Counter


ROLE_TOPIC_PRESETS = {
    "data analyst": ["sql", "joins", "group-by", "subquery", "array", "hash-map", "string", "prefix-sum"],
    "data scientist": ["array", "hash-map", "dynamic-programming", "tree", "graph"],
    "backend developer": ["hash-map", "heap", "graph", "tree", "binary-search"],
    "frontend developer": ["array", "string", "sliding-window", "stack", "hash-map"],
}


LEETCODE_PROBLEM_SET = [
    {"id": 175, "title": "Combine Two Tables", "difficulty": "Easy", "topics": ["sql", "joins"]},
    {"id": 181, "title": "Employees Earning More Than Their Managers", "difficulty": "Easy", "topics": ["sql", "joins", "subquery"]},
    {"id": 182, "title": "Duplicate Emails", "difficulty": "Easy", "topics": ["sql", "group-by"]},
    {"id": 183, "title": "Customers Who Never Order", "difficulty": "Easy", "topics": ["sql", "joins", "subquery"]},
    {"id": 197, "title": "Rising Temperature", "difficulty": "Easy", "topics": ["sql", "joins"]},
    {"id": 577, "title": "Employee Bonus", "difficulty": "Easy", "topics": ["sql", "joins"]},
    {"id": 584, "title": "Find Customer Referee", "difficulty": "Easy", "topics": ["sql"]},
    {"id": 595, "title": "Big Countries", "difficulty": "Easy", "topics": ["sql"]},
    {"id": 596, "title": "Classes More Than 5 Students", "difficulty": "Easy", "topics": ["sql", "group-by"]},
    {"id": 627, "title": "Swap Salary", "difficulty": "Easy", "topics": ["sql"]},
    {"id": 1, "title": "Two Sum", "difficulty": "Easy", "topics": ["array", "hash-map"]},
    {"id": 20, "title": "Valid Parentheses", "difficulty": "Easy", "topics": ["stack", "string"]},
    {"id": 21, "title": "Merge Two Sorted Lists", "difficulty": "Easy", "topics": ["linked-list", "recursion"]},
    {"id": 53, "title": "Maximum Subarray", "difficulty": "Medium", "topics": ["array", "dynamic-programming"]},
    {"id": 70, "title": "Climbing Stairs", "difficulty": "Easy", "topics": ["dynamic-programming"]},
    {"id": 102, "title": "Binary Tree Level Order Traversal", "difficulty": "Medium", "topics": ["tree", "bfs"]},
    {"id": 121, "title": "Best Time to Buy and Sell Stock", "difficulty": "Easy", "topics": ["array", "greedy"]},
    {"id": 125, "title": "Valid Palindrome", "difficulty": "Easy", "topics": ["two-pointers", "string"]},
    {"id": 141, "title": "Linked List Cycle", "difficulty": "Easy", "topics": ["linked-list", "two-pointers"]},
    {"id": 206, "title": "Reverse Linked List", "difficulty": "Easy", "topics": ["linked-list"]},
    {"id": 217, "title": "Contains Duplicate", "difficulty": "Easy", "topics": ["array", "hash-map"]},
    {"id": 238, "title": "Product of Array Except Self", "difficulty": "Medium", "topics": ["array", "prefix-sum"]},
    {"id": 242, "title": "Valid Anagram", "difficulty": "Easy", "topics": ["hash-map", "string"]},
    {"id": 347, "title": "Top K Frequent Elements", "difficulty": "Medium", "topics": ["heap", "hash-map", "array"]},
    {"id": 424, "title": "Longest Repeating Character Replacement", "difficulty": "Medium", "topics": ["sliding-window", "string"]},
    {"id": 567, "title": "Permutation in String", "difficulty": "Medium", "topics": ["sliding-window", "string"]},
    {"id": 704, "title": "Binary Search", "difficulty": "Easy", "topics": ["binary-search"]},
    {"id": 733, "title": "Flood Fill", "difficulty": "Easy", "topics": ["graph", "bfs", "dfs"]},
    {"id": 876, "title": "Middle of the Linked List", "difficulty": "Easy", "topics": ["linked-list", "two-pointers"]},
    {"id": 994, "title": "Rotting Oranges", "difficulty": "Medium", "topics": ["graph", "bfs", "matrix"]},
]

DIFFICULTY_ORDER = {"Easy": 0, "Medium": 1, "Hard": 2}


def _parse_completed_ids(raw: str | None) -> list[int]:
    value = (raw or "").strip()
    if not value:
        return []

    parsed: list[int] = []
    for token in value.replace(";", ",").split(","):
        cleaned = token.strip()
        if cleaned.isdigit():
            parsed.append(int(cleaned))
    return sorted(set(parsed))


def _problem_map() -> dict[int, dict[str, object]]:
    return {problem["id"]: problem for problem in LEETCODE_PROBLEM_SET}


def get_leetcode_menu(
    completed_ids: str | None = None,
    *,
    focus_topics: str | None = None,
    career_target: str | None = None,
    max_recommendations: int = 5,
) -> dict[str, object]:
    """Manual LeetCode progress tracking and next-question suggestions."""
    solved_ids = _parse_completed_ids(completed_ids or os.getenv("LEETCODE_COMPLETED_IDS"))
    focus_list = [item.strip().lower() for item in (focus_topics or "").split(",") if item.strip()]
    normalized_career_target = (career_target or os.getenv("CAREER_TARGET") or "").strip().lower()
    role_topics = ROLE_TOPIC_PRESETS.get(normalized_career_target, [])
    merged_focus = []
    for topic in [*focus_list, *role_topics]:
        if topic and topic not in merged_focus:
            merged_focus.append(topic)
    solved_set = set(solved_ids)
    problems = _problem_map()

    solved_topics = Counter()
    solved_difficulties = Counter()
    for problem_id in solved_ids:
        problem = problems.get(problem_id)
        if not problem:
            continue
        solved_difficulties[str(problem["difficulty"])] += 1
        for topic in problem["topics"]:
            solved_topics[str(topic)] += 1

    unsolved = [problem for problem in LEETCODE_PROBLEM_SET if problem["id"] not in solved_set]

    def score(problem: dict[str, object]) -> tuple[int, int, int, int]:
        topics = [str(topic) for topic in problem["topics"]]
        focus_hits = sum(1 for topic in topics if topic in merged_focus)
        unseen_topics = sum(1 for topic in topics if solved_topics[topic] == 0)
        difficulty_penalty = DIFFICULTY_ORDER.get(str(problem["difficulty"]), 99)
        return (-focus_hits, -unseen_topics, difficulty_penalty, int(problem["id"]))

    recommendations = sorted(unsolved, key=score)[: max(1, max_recommendations)]
    weak_topics = sorted(
        {str(topic) for problem in unsolved for topic in problem["topics"] if solved_topics[str(topic)] == 0}
    )

    return {
        "tracking_mode": "manual",
        "completed_ids": solved_ids,
        "completed_count": len(solved_ids),
        "completed_summary": {
            "difficulty_breakdown": dict(solved_difficulties),
            "topic_coverage": dict(solved_topics),
        },
        "career_target": normalized_career_target,
        "focus_topics": merged_focus,
        "recommendations": recommendations,
        "weak_topics": weak_topics[:8],
        "menu": LEETCODE_PROBLEM_SET,
        "notes": [
            "Mark solved problems by unique LeetCode ids.",
            "Use a comma-separated list such as 1,20,121,242.",
            "Career target can change which topics are prioritized.",
            "For data analyst targets, SQL-heavy problems should usually come first.",
        ],
    }
