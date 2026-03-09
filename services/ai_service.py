"""
AI Service for SmartSage

Handles AI-powered project generation and details.
Provides two main functions:
- generate_project_summaries() - Generate lightweight project summaries only
- generate_project_details() - Generate full project details for a specific project
"""

import os
import json
import re

try:
    import ollama
except ImportError:
    ollama = None

from config import Config
from utils.json_parser import (
    clean_json_response,
    parse_json_response,
    validate_summary_schema,
    validate_detail_schema,
)


def _extract_json_block(text: str) -> str:
    """
    Extract the first complete JSON object/array from a string.
    """
    stack = []
    start = None
    in_string = False
    escape = False

    for idx, ch in enumerate(text):
        if ch == '"' and not escape:
            in_string = not in_string
        if ch == '\\' and not escape:
            escape = True
            continue
        else:
            escape = False

        if not in_string:
            if ch in '{[':
                if start is None:
                    start = idx
                stack.append(ch)
            elif ch in '}]' and stack:
                opener = stack.pop()
                if not stack:
                    return text[start:idx + 1]
    return text


def _balance_quotes(s: str) -> str:
    """
    Ensure that any unterminated string literal is closed.
    """
    in_string = False
    escape = False
    start_idx = None

    for idx, ch in enumerate(s):
        if ch == '"' and not escape:
            in_string = not in_string
            if in_string:
                start_idx = idx
        if ch == '\\' and not escape:
            escape = True
            continue
        escape = False

    if in_string and start_idx is not None:
        insert_pos = len(s)
        for j in range(start_idx + 1, len(s)):
            if s[j] in '}]':
                insert_pos = j
                break
        s = s[:insert_pos] + '"' + s[insert_pos:]
    return s


def _fix_common_json_errors(text: str) -> str:
    """
    Fix common JSON syntax errors that might occur in AI responses.

    Handles:
    - Trailing commas before closing brackets/braces
    - Missing quotes around unquoted keys
    - Basic string escaping issues
    """
    if not text:
        return text

    # Remove trailing commas before closing brackets/braces
    text = re.sub(r',(\s*[}\]])', r'\1', text)

    # Fix unquoted keys (basic pattern: word followed by colon)
    # This is a simple heuristic and might not catch all cases
    text = re.sub(r'(\w+)(?=\s*:)', r'"\1"', text)

    # Balance quotes if needed
    text = _balance_quotes(text)

    return text


def is_json_complete(text):
    """
    Check if JSON response is complete by counting brackets.
    
    Returns True if the number of opening and closing brackets match.
    This is more reliable than just checking if it ends with '}'.
    """
    text = text.strip()
    if not text:
        return False
    
    # Count brackets
    open_braces = text.count('{')
    close_braces = text.count('}')
    open_brackets = text.count('[')
    close_brackets = text.count(']')
    
    return open_braces == close_braces and open_brackets == close_brackets and open_braces > 0


def _parse_json_with_retry(raw_response, max_retries=1):
    """
    Attempt to parse JSON from Ollama response with multiple fallback strategies.

    Returns:
        tuple: (success: bool, data: Any or None, error: str or None)
    """
    cleaned = raw_response.strip()

    # Remove markdown code fences if present
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]

    cleaned = cleaned.strip()

    # first naive parse
    try:
        data = json.loads(cleaned)
        return True, data, None
    except json.JSONDecodeError as e:
        if max_retries > 0:
            print(f"[JSON Parse Warning] initial load failed: {str(e)[:100]}")

            # 1. extract the first json block from the text
            extracted = _extract_json_block(cleaned)
            if extracted != cleaned:
                cleaned = extracted
                try:
                    data = json.loads(cleaned)
                    return True, data, None
                except json.JSONDecodeError:
                    pass

            # 2. fix some common syntactic errors
            fixed = _fix_common_json_errors(cleaned)
            try:
                data = json.loads(fixed)
                return True, data, None
            except json.JSONDecodeError:
                pass

            # 2b. attempt to decode a prefix of the string if it's valid JSON
            try:
                decoder = json.JSONDecoder()
                obj, idx = decoder.raw_decode(fixed)
                return True, obj, None
            except Exception:
                pass

            # 3. attempt to grab substring between first { and last }
            start = cleaned.find('{')
            end = cleaned.rfind('}') + 1
            if start != -1 and end > start:
                substring = cleaned[start:end]
                try:
                    data = json.loads(_fix_common_json_errors(substring))
                    return True, data, None
                except json.JSONDecodeError:
                    pass

        return False, None, f"Invalid JSON: {str(e)}"


def generate_project_summaries(profile_data, project_count=3):
    """
    Generate lightweight project summaries only (not full details).

    This function generates brief project cards to show a preview of
    potential projects. Full details are generated later when the user
    clicks on a project.

    Args:
        profile_data (dict): Student profile containing:
            - name, email, level, domain, skills, experience, time, team, goal, ptype
        project_count (int): Number of projects to generate (1-7)

    Returns:
        dict: Standardized API response {
            "status": "success"|"error",
            "message": str,
            "data": list of {
                "title": str,
                "summary": str,
                "tags": list[str]
            } or null
        }
    """
    if ollama is None:
        return {
            "status": "error",
            "message": "ollama package not installed",
            "data": None
        }

    try:
        # Load prompt template
        prompt_path = os.path.join("prompts", "project_prompt.txt")
        with open(prompt_path, "r", encoding="utf-8") as file:
            template = file.read()

        # Format prompt with profile data
        prompt = template.format(
            name=profile_data.get("name", ""),
            email=profile_data.get("email", ""),
            level=profile_data.get("level", ""),
            ptype=profile_data.get("ptype", ""),
            domain=profile_data.get("domain", ""),
            skills=profile_data.get("skills", ""),
            experience=profile_data.get("experience", ""),
            time=profile_data.get("time", ""),
            team=profile_data.get("team", ""),
            goal=profile_data.get("goal", ""),
            project_count=project_count
        )

        # Model options to prevent truncation
        options = {
            "temperature": 0.2,
            "num_predict": 1200  # Conservative token limit to prevent truncation
        }

        # Retry loop for generation + parsing
        max_generation_retries = 2
        for retry_attempt in range(max_generation_retries):
            # Create prompt - use stricter prompt on retry
            if retry_attempt > 0:
                # Retry with stricter prompt
                prompt = f"""
Generate {project_count} unique academic project ideas for a student with the following profile:

Name: {profile_data.get("name", "")}
Level: {profile_data.get("level", "")}
Domain: {profile_data.get("domain", "")}
Skills: {profile_data.get("skills", "")}
Experience: {profile_data.get("experience", "")}
Time Available: {profile_data.get("time", "")}
Team Size: {profile_data.get("team", "")}
Goal: {profile_data.get("goal", "")}

IMPORTANT: Your previous response was truncated.
Return ONLY valid JSON.
Do not include explanations.
Ensure all brackets are closed.

Return ONLY valid JSON in the following format:

{{
 "projects":[
   {{
     "title":"",
     "summary":"",
     "tags":[]
   }}
 ]
}}

Each project must contain:
- title: A clear, concise project title
- summary: A brief 2-3 sentence description
- tags: Array of 3-5 relevant technology tags

Generate exactly {project_count} projects.
"""
            else:
                # Initial prompt - more detailed
                prompt = f"""
Generate {project_count} unique academic project ideas for a student.

Student Profile:
- Name: {profile_data.get("name", "")}
- Level: {profile_data.get("level", "")}
- Domain: {profile_data.get("domain", "")}
- Skills: {profile_data.get("skills", "")}
- Experience: {profile_data.get("experience", "")}
- Time Available: {profile_data.get("time", "")}
- Team Size: {profile_data.get("team", "")}
- Goal: {profile_data.get("goal", "")}

Return ONLY valid JSON in the following format:

{{
 "projects":[
   {{
     "title":"",
     "summary":"",
     "tags":[]
   }}
 ]
}}

Each project must contain:
title: A clear, concise project title
summary: A brief 2-3 sentence description
tags: Array of 3-5 relevant technology tags

Generate exactly {project_count} projects.
Ensure JSON is complete and all brackets are closed.
"""
            
            raw_response = None
            for attempt in range(2):
                try:
                    response = ollama.chat(
                        model=Config.OLLAMA_MODEL,
                        messages=[{"role": "user", "content": prompt}],
                        options=options,
                        stream=False
                    )
                    raw_response = response.get("message", {}).get("content", "")
                    if raw_response:
                        break
                except Exception as e:
                    print(f"[Ollama Error - Attempt {attempt + 1}] {str(e)}")
                    if attempt == 1:
                        if retry_attempt < max_generation_retries - 1:
                            print(f"[Ollama Retry] Retrying generation ({retry_attempt + 1}/{max_generation_retries})...")
                            continue
                        else:
                            return {
                                "status": "error",
                                "message": f"Ollama connection failed: {str(e)}",
                                "data": None
                            }

            if not raw_response:
                if retry_attempt < max_generation_retries - 1:
                    print(f"[Empty Response Retry] Retrying generation...")
                    continue
                return {
                    "status": "error",
                    "message": "No response from Ollama",
                    "data": None
                }

            # Check if response appears truncated using improved detection
            is_truncated = not is_json_complete(raw_response)
            if is_truncated:
                print(f"[Truncation Detected] JSON brackets don't match - retrying generation")
                if retry_attempt < max_generation_retries - 1:
                    print(f"[Generation Retry] Attempt {retry_attempt + 2}/{max_generation_retries}...")
                    continue
                else:
                    snippet = raw_response if len(raw_response) < 500 else raw_response[:500] + '...'
                    return {
                        "status": "error",
                        "message": f"AI response truncated after {max_generation_retries} retries",
                        "data": None
                    }

            # Parse JSON with retry logic
            success, parsed_data, parse_error = _parse_json_with_retry(raw_response, max_retries=2)

            if not success:
                if retry_attempt < max_generation_retries - 1:
                    print(f"[Parsing Retry] JSON parsing failed, retrying generation...")
                    continue
                snippet = raw_response if raw_response and len(raw_response) < 500 else (raw_response[:500] + '...' if raw_response else '')
                return {
                    "status": "error",
                    "message": f"Invalid JSON response from AI: {parse_error}",
                    "data": None
                }

            # Validate schema
            validation = validate_summary_schema(parsed_data)
            if not validation["valid"]:
                if retry_attempt < max_generation_retries - 1:
                    print(f"[Schema Validation Retry] Schema invalid ({validation['error']}), retrying...")
                    continue
                return {
                    "status": "error",
                    "message": f"Schema validation failed: {validation['error']}",
                    "data": None
                }

            # Success: return structured response
            return {
                "status": "success",
                "message": f"Generated {len(parsed_data['projects'])} project summaries successfully",
                "data": parsed_data["projects"]
            }

    except Exception as e:
        print(f"[Generate Project Summaries Error] {str(e)}")
        return {
            "status": "error",
            "message": f"Unexpected error: {str(e)}",
            "data": None
        }


def generate_project_details(project_title, profile_data=None):
    """
    Generate full project details for a specific project.

    This function generates complete project information including:
    - technologies_required
    - architecture_overview
    - implementation_roadmap
    - resources

    Args:
        project_title (str): The title of the project to generate details for
        profile_data (dict, optional): User profile for context (if available)

    Returns:
        dict: Standardized API response {
            "status": "success"|"error",
            "message": str,
            "data": {
                "title": str,
                "sections": {
                    "technologies_required": dict,
                    "architecture_overview": dict,
                    "implementation_roadmap": list,
                    "resources": dict
                }
            } or null
        }
    """
    if ollama is None:
        return {
            "status": "error",
            "message": "ollama package not installed",
            "data": None
        }

    try:
        # Model options for detailed generation
        options = {
            "temperature": 0.2,
            "num_predict": 1200  # Conservative token limit to prevent truncation
        }

        # Retry loop
        max_retries = 2
        for retry_attempt in range(max_retries):
            # Create prompt - use stricter prompt on retry
            if retry_attempt > 0:
                # Retry with stricter prompt
                prompt = f"""
Generate detailed implementation guidelines for the project: "{project_title}"

IMPORTANT: Your previous response was truncated.
Return ONLY valid JSON.
Do not include explanations.
Ensure all brackets are closed.

Return ONLY valid JSON in this EXACT format:

{{
    "title": "{project_title}",
    "sections": {{
        "technologies_required": {{
            "machine_learning": "ML libraries/frameworks or empty string",
            "database": "database technologies",
            "cloud": "cloud platforms/services",
            "frontend": "frontend technologies"
        }},
        "architecture_overview": {{
            "core_logic": "core logic explanation",
            "system_flow": ["Step 1", "Step 2", "Step 3", "Step 4"]
        }},
        "implementation_roadmap": [
            {{"step": 1, "title": "Phase 1", "description": "phase 1 description"}},
            {{"step": 2, "title": "Phase 2", "description": "phase 2 description"}},
            {{"step": 3, "title": "Phase 3", "description": "phase 3 description"}},
            {{"step": 4, "title": "Phase 4", "description": "phase 4 description"}}
        ],
        "resources": {{
            "youtube": ["tutorial 1", "tutorial 2"],
            "courses": ["course 1", "course 2"],
            "documentation": ["doc 1", "doc 2"],
            "github_repos": ["repo 1", "repo 2"],
            "articles": ["article 1", "article 2"]
        }}
    }}
}}
"""
            else:
                # Initial detailed prompt
                user_level = profile_data.get("level", "Beginner") if profile_data else "Intermediate"
                prompt = f"""
Generate detailed implementation guidelines for the project: "{project_title}" for a {user_level} level developer.

Return ONLY valid JSON in this EXACT format:

{{
    "title": "{project_title}",
    "sections": {{
        "technologies_required": {{
            "machine_learning": "ML libraries/frameworks if applicable, or empty string",
            "database": "database technologies required",
            "cloud": "cloud platforms/services needed",
            "frontend": "frontend technologies to use"
        }},
        "architecture_overview": {{
            "core_logic": "explanation of core logic and component interactions",
            "system_flow": ["Step 1: description", "Step 2: description", "Step 3: description", "Step 4: description"]
        }},
        "implementation_roadmap": [
            {{"step": 1, "title": "Planning & Setup", "description": "detailed description of planning phase"}},
            {{"step": 2, "title": "Core Development", "description": "detailed description of development phase"}},
            {{"step": 3, "title": "Testing & Integration", "description": "detailed description of testing phase"}},
            {{"step": 4, "title": "Deployment & Documentation", "description": "detailed description of deployment phase"}}
        ],
        "resources": {{
            "youtube": ["YouTube tutorial 1", "YouTube tutorial 2"],
            "courses": ["Online course 1", "Online course 2"],
            "documentation": ["Official documentation 1", "Official documentation 2"],
            "github_repos": ["GitHub repository 1", "GitHub repository 2"],
            "articles": ["Technical article 1", "Technical article 2"]
        }}
    }}
}}

Ensure ALL brackets are properly closed and JSON is valid.
"""

            raw_response = None
            for attempt in range(2):
                try:
                    response = ollama.chat(
                        model=Config.OLLAMA_MODEL,
                        messages=[{"role": "user", "content": prompt}],
                        options=options,
                        stream=False
                    )
                    raw_response = response.get("message", {}).get("content", "")
                    if raw_response:
                        break
                except Exception as e:
                    print(f"[Ollama Error - Attempt {attempt + 1}] {str(e)}")
                    if attempt == 1 and retry_attempt < max_retries - 1:
                        print(f"[Ollama Retry] Retrying generation...")
                        continue
                    elif attempt == 1:
                        return {
                            "status": "error",
                            "message": f"Ollama connection failed: {str(e)}",
                            "data": None
                        }

            if not raw_response:
                if retry_attempt < max_retries - 1:
                    print(f"[Empty Response Retry] Retrying generation...")
                    continue
                return {
                    "status": "error",
                    "message": "No response from Ollama",
                    "data": None
                }

            # Check if response appears truncated using improved detection
            is_truncated = not is_json_complete(raw_response)
            if is_truncated:
                print(f"[Truncation Detected] JSON brackets don't match - retrying generation...")
                if retry_attempt < max_retries - 1:
                    continue
                else:
                    return {
                        "status": "error",
                        "message": f"AI response truncated after {max_retries} retries",
                        "data": None
                    }

            # Parse JSON with retry logic
            success, parsed_data, parse_error = _parse_json_with_retry(raw_response, max_retries=2)

            if not success:
                if retry_attempt < max_retries - 1:
                    print(f"[Parsing Retry] JSON parsing failed, retrying generation...")
                    continue
                return {
                    "status": "error",
                    "message": f"Invalid JSON response from AI: {parse_error}",
                    "data": None
                }

            # Validate schema
            validation = validate_detail_schema(parsed_data)
            if not validation["valid"]:
                if retry_attempt < max_retries - 1:
                    print(f"[Schema Validation Retry] Schema invalid, retrying...")
                    continue
                return {
                    "status": "error",
                    "message": f"Schema validation failed: {validation['error']}",
                    "data": None
                }

            # Success: return structured response
            return {
                "status": "success",
                "message": f"Generated details for project: {project_title}",
                "data": parsed_data
            }

    except Exception as e:
        print(f"[Generate Project Details Error] {str(e)}")
        return {
            "status": "error",
            "message": f"Unexpected error: {str(e)}",
            "data": None
        }
