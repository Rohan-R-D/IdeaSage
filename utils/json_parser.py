"""
JSON Parser and Cleaning Utilities for SmartSage

Provides utilities for cleaning, validating, and parsing JSON responses
from the AI service, particularly for handling Ollama responses that may
contain markdown artifacts or formatting issues.
"""

import json
import re


def clean_json_response(raw_response):
    """
    Clean Ollama response by removing markdown artifacts and trimming whitespace.

    This will strip common markdown fences (```json, ```), leading/trailing
    text outside of the first JSON-like object/array and perform lightweight
    normalizations before parsing.

    Args:
        raw_response (str): Raw response from Ollama

    Returns:
        str: Cleaned JSON-like string ready for json.loads()
    """
    response = raw_response
    # Strip markdown code fences
    if response.startswith('```'):
        # Remove opening fence
        response = re.sub(r'^```(?:json)?\s*', '', raw_response, flags=re.MULTILINE)
        # Remove closing fence
        response = re.sub(r'\s*```$', '', response, flags=re.MULTILINE)
    
    # Find the first '{' or '[' and last '}' or ']'
    first_brace = response.find('{')
    first_bracket = response.find('[')
    
    # Determine where the JSON actually starts
    if first_brace == -1 and first_bracket == -1:
        raise ValueError("No JSON object or array found in response")
    
    if first_brace == -1:
        start = first_bracket
    elif first_bracket == -1:
        start = first_brace
    else:
        start = min(first_brace, first_bracket)
    
    # Find the last closing delimiter
    last_brace = response.rfind('}')
    last_bracket = response.rfind(']')
    
    if last_brace == -1 and last_bracket == -1:
        raise ValueError("No JSON closing delimiter found in response")
    
    end = max(last_brace, last_bracket) + 1
    
    # Extract and return cleaned JSON
    return response[start:end].strip()


def parse_json_response(raw_response):
    """
    Parse a raw response from Ollama into a Python dictionary.

    Attempts to clean the response first, then parse it.

    Args:
        raw_response (str): Raw response from Ollama

    Returns:
        dict or list: Parsed JSON data

    Raises:
        ValueError: If JSON cannot be parsed after cleaning
    """
    try:
        # Try parsing as-is first
        return json.loads(raw_response)
    except json.JSONDecodeError:
        # Try cleaning and parsing
        cleaned = clean_json_response(raw_response)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON after cleaning: {e}")


def validate_summary_schema(data):
    """
    Validate if data conforms to the project summary schema.

    Expected format:
    {
        "projects": [
            {
                "title": str,
                "summary": str,
                "tags": list[str]
            },
            ...
        ]
    }

    Returns:
        dict: {"valid": bool, "error": str or None}
    """
    if not isinstance(data, dict):
        return {"valid": False, "error": "Data must be a JSON object"}

    if "projects" not in data:
        return {"valid": False, "error": "Missing required key: projects"}

    if not isinstance(data["projects"], list):
        return {"valid": False, "error": "projects must be a list"}

    if len(data["projects"]) == 0:
        return {"valid": False, "error": "projects list cannot be empty"}

    # Validate each project summary
    for i, project in enumerate(data["projects"]):
        if not isinstance(project, dict):
            return {"valid": False, "error": f"Project {i} must be a dict"}

        for key in ["title", "summary", "tags"]:
            if key not in project:
                return {"valid": False, "error": f"Project {i} missing required key: {key}"}

        if not isinstance(project["title"], str):
            return {"valid": False, "error": f"Project {i} title must be a string"}

        if not isinstance(project["summary"], str):
            return {"valid": False, "error": f"Project {i} summary must be a string"}

        if not isinstance(project["tags"], list):
            return {"valid": False, "error": f"Project {i} tags must be a list"}

    return {"valid": True, "error": None}


def validate_detail_schema(data):
    """
    Validate if data conforms to the project detail schema.

    Expected format:
    {
        "title": str,
        "sections": {
            "technologies_required": {
                "machine_learning": str,
                "database": str,
                "cloud": str,
                "frontend": str
            },
            "architecture_overview": {
                "core_logic": str,
                "system_flow": list[str]
            },
            "implementation_roadmap": [
                {
                    "step": int,
                    "title": str,
                    "description": str
                },
                ...
            ],
            "resources": {
                "youtube": list[str],
                "courses": list[str],
                "documentation": list[str],
                "github_repos": list[str],
                "articles": list[str]
            }
        }
    }

    Returns:
        dict: {"valid": bool, "error": str or None}
    """
    if not isinstance(data, dict):
        return {"valid": False, "error": "Data must be a JSON object"}

    if "title" not in data:
        return {"valid": False, "error": "Missing required key: title"}

    if "sections" not in data:
        return {"valid": False, "error": "Missing required key: sections"}

    if not isinstance(data["sections"], dict):
        return {"valid": False, "error": "sections must be a dict"}

    sections = data["sections"]

    # Validate technologies_required
    if "technologies_required" not in sections:
        return {"valid": False, "error": "Missing required section: technologies_required"}
    if not isinstance(sections.get("technologies_required"), dict):
        return {"valid": False, "error": "technologies_required must be a dict"}

    # Validate architecture_overview
    if "architecture_overview" not in sections:
        return {"valid": False, "error": "Missing required section: architecture_overview"}
    if not isinstance(sections.get("architecture_overview"), dict):
        return {"valid": False, "error": "architecture_overview must be a dict"}
    
    arch = sections.get("architecture_overview", {})
    if "system_flow" in arch and not isinstance(arch["system_flow"], list):
        return {"valid": False, "error": "system_flow must be a list"}

    # Validate implementation_roadmap
    if "implementation_roadmap" not in sections:
        return {"valid": False, "error": "Missing required section: implementation_roadmap"}
    if not isinstance(sections.get("implementation_roadmap"), list):
        return {"valid": False, "error": "implementation_roadmap must be a list"}
    
    roadmap = sections.get("implementation_roadmap", [])
    if len(roadmap) == 0:
        return {"valid": False, "error": "implementation_roadmap cannot be empty"}
    
    for i, item in enumerate(roadmap):
        if not isinstance(item, dict):
            return {"valid": False, "error": f"Roadmap item {i} must be a dict"}
        if "step" not in item or "title" not in item or "description" not in item:
            return {"valid": False, "error": f"Roadmap item {i} missing required fields (step, title, description)"}

    # Validate resources
    if "resources" not in sections:
        return {"valid": False, "error": "Missing required section: resources"}
    if not isinstance(sections.get("resources"), dict):
        return {"valid": False, "error": "resources must be a dict"}

    return {"valid": True, "error": None}
