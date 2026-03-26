import json
import httpx
from typing import Any

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from config import settings


def _parse_json(raw: str) -> Any:
    """Strip markdown fences and parse JSON safely."""
    raw = raw.strip()
    if raw.startswith("```"):
        lines = raw.split("\n")
        raw = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])
    return json.loads(raw)


async def generate_with_gemini(prompt: str) -> Any:
    if not GEMINI_AVAILABLE:
        raise RuntimeError("google-generativeai package not installed.")
    if not settings.GOOGLE_API_KEY:
        raise RuntimeError("GOOGLE_API_KEY is not set. Please set it in your .env file to use Gemini.")
    genai.configure(api_key=settings.GOOGLE_API_KEY)

    # Use a priority list of models verified to work with the user's specific API key.
    # Discovery showed access to experimental 2.5 and 2.0 versions.
    candidates = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-flash-latest",
        "gemini-pro-latest",
        "gemini-1.5-flash",  # Legacy fallback
    ]

    last_exc = None
    for model_name in candidates:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            if not response or not response.text:
                raise RuntimeError("AI returned an empty response.")
            return _parse_json(response.text)
        except Exception as e:
            last_exc = e
            # Try next model
            continue

    raise RuntimeError(
        f"AI generation failed for all tried Gemini models ({', '.join(candidates)}): {last_exc}"
    )


async def generate_with_ollama(prompt: str, model: str = "mistral") -> Any:
    url = f"{settings.OLLAMA_BASE_URL}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "format": "json",
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        try:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
        except httpx.HTTPStatusError as e:
            # Include any response body to help debug why the model failed.
            body = ""
            try:
                body = e.response.text
            except Exception:
                pass
            
            error_msg = body or str(e)
            if "CUDA error" in error_msg:
                error_msg = f"Ollama GPU resource issue (CUDA error). {error_msg}"
            
            raise RuntimeError(
                f"Ollama request failed (status={e.response.status_code}): {error_msg}"
            )
        except Exception as e:
            raise RuntimeError(f"Ollama request failed: {e}")

        data = resp.json()
        return _parse_json(data.get("response", "[]"))


async def generate_ideas(
    prompt: str,
    model: str = "gemini",
    ollama_model: str = "mistral",
) -> Any:
    """Route to the appropriate AI provider with fallbacks. Returns (data, actual_model)."""
    if model == "ollama":
        try:
            return await generate_with_ollama(prompt, ollama_model), "ollama"
        except Exception as e:
            # Only fallback to Gemini if explicitly enabled in config
            if settings.ENABLE_AI_FALLBACK and settings.GOOGLE_API_KEY:
                print(f"Ollama failed, falling back to Gemini: {e}")
                return await generate_with_gemini(prompt), "gemini"
            raise RuntimeError(f"Ollama failed: {e}")
    
    # Default to Gemini (no fallback to Ollama from Gemini usually makes sense)
    return await generate_with_gemini(prompt), "gemini"
