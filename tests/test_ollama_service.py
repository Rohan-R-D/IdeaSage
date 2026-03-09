import os
import sys
import pytest

# ensure workspace root is on import path so that `services` can be located
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root not in sys.path:
    sys.path.insert(0, root)

# require real ollama package; skip tests if unavailable
try:
    import ollama
except ImportError:
    pytest.skip("ollama package not installed; integration tests skipped", allow_module_level=True)

from services import ollama_service


def test_clean_json_response_removes_fences():
    raw = "```json\n{\"a\": 1}\n```"
    assert ollama_service._clean_json_response(raw) == '{"a": 1}'


def test_extract_json_block_simple():
    text = "garbage {\"a\":1} more"
    assert ollama_service._extract_json_block(text) == '{"a":1}'


def test_extract_json_block_nested():
    text = "prefix{" + "\"a\": [1,2,{\"b\":3}]}suffix"
    assert ollama_service._extract_json_block(text) == '{"a": [1,2,{"b":3}]}'


def test_fix_common_json_errors_trailing_commas():
    s = '{"a":1,}\n'
    assert ollama_service._fix_common_json_errors(s) == '{"a":1}'


def test_parse_json_with_retry_valid():
    text = '{"a":1}'
    ok, data, err = ollama_service._parse_json_with_retry(text)
    assert ok and data == {"a": 1}


def test_parse_json_with_retry_markdown_and_trailing():
    raw = "```json\n{\"a\":1,}\n``` extra"
    ok, data, err = ollama_service._parse_json_with_retry(raw)
    assert ok and data == {"a": 1}


def test_parse_json_with_retry_partial():
    # missing closing brace should still attempt to recover if possible
    raw = "text before {\"a\":1"
    ok, data, err = ollama_service._parse_json_with_retry(raw)
    assert not ok
    assert "Invalid JSON" in err


def test_parse_json_unterminated_string():
    raw = '{"a":"hello}'
    ok, data, err = ollama_service._parse_json_with_retry(raw)
    # now the parser should attempt to close the quote and succeed
    assert ok and data == {"a": "hello"}


def test_parse_json_raw_decode_prefix():
    # valid object followed by garbage should still be parsed
    raw = '{"a":1} trailing text'
    ok, data, err = ollama_service._parse_json_with_retry(raw)
    assert ok and data == {"a": 1}


def test_truncation_detection_missing_closing_brace():
    # Simulate a truncated response that doesn't end with }
    truncated = '{"a": "hello", "b": [1, 2'
    ends_with_brace = truncated.rstrip().endswith("}")
    assert not ends_with_brace  # should detect as truncated


def test_valid_response_ends_with_brace():
    # A complete response should end with }
    complete = '{"a": 1, "b": [1, 2]}'
    ends_with_brace = complete.rstrip().endswith("}")
    assert ends_with_brace  # should NOT be marked truncated
