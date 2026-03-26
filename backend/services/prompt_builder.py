from typing import List


# Domain → suggested skills mapping
DOMAIN_SKILLS: dict[str, list[str]] = {
    "AI": ["Python", "TensorFlow", "PyTorch", "Scikit-learn", "NumPy", "Pandas"],
    "Machine Learning": ["Python", "Scikit-learn", "XGBoost", "Pandas", "Matplotlib"],
    "Data Science": ["Python", "Pandas", "NumPy", "Matplotlib", "Seaborn", "SQL"],
    "Web Development": ["HTML", "CSS", "JavaScript", "React", "Node.js", "FastAPI"],
    "App Development": ["Flutter", "React Native", "Kotlin", "Swift", "Firebase"],
    "DevOps": ["Docker", "Kubernetes", "CI/CD", "Linux", "Terraform", "Ansible"],
    "Cyber Security": ["Python", "Network Security", "Wireshark", "Kali Linux", "OWASP"],
    "Blockchain": ["Solidity", "Ethereum", "Web3.js", "Smart Contracts", "IPFS"],
    "IoT": ["Arduino", "Raspberry Pi", "MQTT", "Python", "C++", "AWS IoT"],
    "Robotics": ["ROS", "Python", "C++", "OpenCV", "Arduino", "Gazebo"],
}


def build_generation_prompt(
    domain: str,
    skills: List[str],
    duration: str,
    team_size: int,
    difficulty: str,
    project_type: str,
    num_ideas: int,
) -> str:
    skills_str = ", ".join(skills) if skills else "general programming"
    return f"""You are a senior academic project advisor with 15 years of experience mentoring students.

Generate exactly {num_ideas} unique and innovative {difficulty.lower()} level {project_type.lower()} ideas.

CONTEXT:
- Domain(s): {domain}
- Skills/Technologies: {skills_str}
- Project Duration: {duration}
- Team Size: {team_size} member(s)
- Difficulty: {difficulty}
- Project Type: {project_type}

REQUIREMENTS:
- Each idea must be practical, feasible within the given duration, and appropriate for the team size.
- Ideas should be innovative — avoid clichéd topics like "to-do app" or "basic CRUD".
- Each idea should leverage the listed skills.

Return ONLY a valid JSON array (no markdown, no explanation) with exactly {num_ideas} objects.
Each object must have this exact structure:
{{
  "title": "string",
  "description": "2-3 sentence overview",
  "tech_stack": ["list", "of", "technologies"],
  "scores": {{
    "uniqueness": <1-10 float>,
    "feasibility": <1-10 float>,
    "difficulty": <1-10 float>,
    "industry_relevance": <1-10 float>,
    "resume_impact": <1-10 float>
  }},
  "ai_confidence": <0.0-1.0 float>,
  "cost_estimate": "e.g. $0 - $50 (open source tools only)",
  "datasets": ["list of suggested datasets or APIs"]
}}"""


def build_detail_prompt(card_title: str, card_description: str, tech_stack: list) -> str:
    tech_str = ", ".join(tech_stack)
    return f"""You are a senior software architect and academic project mentor.

Create a comprehensive project documentation page for the following project:

Title: {card_title}
Description: {card_description}
Tech Stack: {tech_str}

Return ONLY a valid JSON object (no markdown, no explanation) with this exact structure:
{{
  "problem_statement": "detailed problem statement (3-4 sentences)",
  "tech_explanations": {{
    "<technology_name>": "why this technology is used and how"
  }},
  "score_explanations": {{
    "uniqueness": "explanation",
    "feasibility": "explanation",
    "difficulty": "explanation",
    "industry_relevance": "explanation",
    "resume_impact": "explanation"
  }},
  "workflow": ["Step 1: ...", "Step 2: ...", "..."],
  "architecture": "High-level system architecture description (3-4 sentences)",
  "timeline": [
    {{"week": "Week 1-2", "tasks": ["task1", "task2"]}},
    ...
  ],
  "file_structure": "tree-style file/folder structure as a string",
  "datasets": ["dataset name and link or description"],
  "future_scope": ["future enhancement 1", "future enhancement 2"],
  "feature_recommendations": ["recommended feature 1", "recommended feature 2"]
}}"""


def get_suggested_skills(domain: str) -> List[str]:
    suggestions = []
    for d in domain.split("+"):
        d = d.strip()
        suggestions.extend(DOMAIN_SKILLS.get(d, []))
    return list(dict.fromkeys(suggestions))  # deduplicate preserving order
