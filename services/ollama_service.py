import os
import json

# Ollama is an optional dependency; tests and environments without the package
# should still be able to import this module.  We lazily handle the missing
# client when attempting to generate projects.
try:
    import ollama
except ImportError:
    ollama = None

import re
from config import Config


# ============================================
# JSON Schema Validation
# ============================================

REQUIRED_TOP_KEYS = ["projects"]
REQUIRED_SECTIONS = ["technologies_required", "architecture_overview", "implementation_roadmap", "resources"]

def validate_project_schema(data):
    """
    Validate if the AI output conforms to the required schema.
    
    Returns:
        dict: {"valid": bool, "error": str or None}
    """
    if not isinstance(data, dict):
        return {"valid": False, "error": "Data must be a JSON object (not array or string)"}
    
    # Check required top-level keys
    for key in REQUIRED_TOP_KEYS:
        if key not in data:
            return {"valid": False, "error": f"Missing required key: {key}"}
    
    # Validate projects is a list
    if not isinstance(data.get("projects"), list):
        return {"valid": False, "error": "projects must be a list"}
    
    projects = data["projects"]
    if len(projects) == 0:
        return {"valid": False, "error": "projects list cannot be empty"}
    
    # Validate each project
    for i, project in enumerate(projects):
        if not isinstance(project, dict):
            return {"valid": False, "error": f"Project {i} must be a dict"}
        
        # Check required top-level keys for each project
        for key in ["title", "summary", "tags", "sections"]:
            if key not in project:
                return {"valid": False, "error": f"Project {i} missing required key: {key}"}
        
        # Validate sections
        if not isinstance(project.get("sections"), dict):
            return {"valid": False, "error": f"Project {i} sections must be a dict"}
        
        sections = project["sections"]
        for section in REQUIRED_SECTIONS:
            if section not in sections:
                return {"valid": False, "error": f"Project {i} missing required section: {section}"}
        
        # Validate technologies_required is a dict
        if not isinstance(sections.get("technologies_required"), dict):
            return {"valid": False, "error": f"Project {i} technologies_required must be a dict"}
        
        # Validate architecture_overview is a dict
        if not isinstance(sections.get("architecture_overview"), dict):
            return {"valid": False, "error": f"Project {i} architecture_overview must be a dict"}
        
        # Validate implementation_roadmap is a list
        if not isinstance(sections.get("implementation_roadmap"), list):
            return {"valid": False, "error": f"Project {i} implementation_roadmap must be a list"}
        
        # Validate resources is a dict
        if not isinstance(sections.get("resources"), dict):
            return {"valid": False, "error": f"Project {i} resources must be a dict"}
        
        # Validate tags is a list
        if not isinstance(project.get("tags"), list):
            return {"valid": False, "error": f"Project {i} tags must be a list"}
    
    return {"valid": True, "error": None}


import re

def _clean_json_response(raw_response):
    """
    Clean Ollama response by removing markdown artifacts and trimming whitespace.

    This will strip common markdown fences (```json, ```), leading/trailing
    text outside of the first JSON-like object/array and perform a few
    lightweight normalizations before we even try to parse.

    Args:
        raw_response (str): Raw response from Ollama

    Returns:
        str: Cleaned string that hopefully contains just JSON
    """
    if not raw_response:
        return ""

    cleaned = raw_response.strip()

    # Remove markdown code fences if present
    # (```json, ``` or ```
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]

    # Trim again after fence removal
    cleaned = cleaned.strip()

    return cleaned


def _extract_json_block(text: str) -> str:
    """
    Extract the first complete JSON object/array from a string.

    This walks through the text looking for the first opening ``{`` or ``[``
    and then attempts to match it with the proper closing bracket taking into
    account string literals and escaped characters.  If a complete block is
    found, it is returned; otherwise the original text is returned unchanged.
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
                    # found matching closing for the first opener
                    return text[start:idx + 1]
    return text


def _balance_quotes(s: str) -> str:
    """
    Ensure that any unterminated string literal is closed by inserting a
    trailing double-quote before the next structural delimiter (``}`` or ``]``)
    or at the very end of the string.

    This works by scanning the input and maintaining an "in_string" flag so we
    can locate the start of an unmatched opening quote.  If we finish the scan
    still in a string, we know where to close it.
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
        # choose insertion point: before the next closing brace/bracket or end
        insert_pos = len(s)
        for j in range(start_idx + 1, len(s)):
            if s[j] in '}]':
                insert_pos = j
                break
        s = s[:insert_pos] + '"' + s[insert_pos:]
    return s


def _fix_common_json_errors(s: str) -> str:
    """
    Apply simple fixes to common JSON formatting mistakes.

    - remove trailing commas in objects/arrays
    - optionally convert single quotes to double (naive)
    - close an unterminated quote if detected
    - strip text outside of the JSON block if still present
    """
    # strip text outside the json block
    s = s.strip()
    # remove trailing commas before } or ]
    s = re.sub(r',\s*([}\]])', r'\1', s)
    # naive single->double quote fix (only when value boundaries look like JSON)
    if "'" in s and '"' not in s:
        s = s.replace("'", '"')
    # balance quotes
    s = _balance_quotes(s)
    return s


def _parse_json_with_retry(raw_response, max_retries=1):
    """
    Attempt to parse JSON from Ollama response with multiple fallback strategies.

    Returns:
        tuple: (success: bool, data: Any or None, error: str or None)
    """
    cleaned = _clean_json_response(raw_response)

    # first naive parse
    try:
        data = json.loads(cleaned)
        return True, data, None
    except json.JSONDecodeError as e:
        # initial failure; we'll try progressively more aggressive recovery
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
                # raw_decode returns the object and the index where parsing ended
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

        # if we reach here parsing failed completely
        return False, None, f"Invalid JSON: {str(e)}"


def generate_projects(profile_data, project_count=1):
    """
    Generate structured project recommendations from Ollama AI.
    
    Uses strict JSON schema enforcement and model options for stability.
    
    Args:
        profile_data (dict): Student profile containing name, email, level, domain, skills, etc.
        project_count (int): Number of projects to generate (1-7)
        
    Returns:
        dict: Standardized API response {
            "status": "success"|"error",
            "message": str,
            "data": validated project object or null
        }
    """
    if ollama is None:
        # Rice: return structured failure so callers don't crash if the dependency
        # is not installed.  Tests will typically bypass actual generation when
        # the package is missing.
        return {"status": "error", "message": "ollama package not installed", "data": None}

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
        
        # Set model options for stability and JSON consistency
        options = {
            "temperature": 0.2,  # Low temperature for deterministic output
            "num_predict": 1200   # Increased token generation limit to prevent truncation
        }
        
        # Retry loop for generation + parsing
        max_generation_retries = 2
        for retry_attempt in range(max_generation_retries):
            # Call Ollama with connection retries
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
                    if attempt == 1:  # Last attempt failed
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
            
            # Check if response appears truncated
            is_truncated = not raw_response.rstrip().endswith("}")
            if is_truncated:
                print(f"[Truncation Detected] Response does not end with '}}' - retrying generation")
                if retry_attempt < max_generation_retries - 1:
                    print(f"[Generation Retry] Attempt {retry_attempt + 2}/{max_generation_retries}...")
                    continue
                else:
                    snippet = raw_response if len(raw_response) < 500 else raw_response[:500] + '...'
                    return {
                        "status": "error",
                        "message": f"AI response truncated after {max_generation_retries} retries | raw_output: {snippet}",
                        "data": None
                    }
            
            # Parse JSON with retry logic
            success, parsed_data, parse_error = _parse_json_with_retry(raw_response, max_retries=2)
            
            if not success:
                if retry_attempt < max_generation_retries - 1:
                    print(f"[Parsing Retry] JSON parsing failed, retrying generation...")
                    continue
                # All retries exhausted
                snippet = raw_response if raw_response and len(raw_response) < 500 else (raw_response[:500] + '...' if raw_response else '')
                return {
                    "status": "error",
                    "message": f"Invalid JSON response from AI: {parse_error} | raw_output: {snippet}",
                    "data": None
                }
            
            # Validate schema
            validation = validate_project_schema(parsed_data)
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
                "message": f"Generated {len(parsed_data['projects'])} projects successfully",
                "data": parsed_data["projects"]
            }
    
    except Exception as e:
        print(f"[Generate Projects Error] {str(e)}")
        return {
            "status": "error",
            "message": f"Unexpected error: {str(e)}",
            "data": None
        }
