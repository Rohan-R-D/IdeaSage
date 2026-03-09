import os
import sys
import pytest
import json

# ensure workspace root is on import path
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root not in sys.path:
    sys.path.insert(0, root)

from services.recommendation_service import (
    calculate_tag_similarity,
    parse_project_tags,
)


def test_tag_similarity_identical():
    """Test similarity of identical tag lists."""
    tags1 = ['python', 'web', 'flask']
    tags2 = ['python', 'web', 'flask']
    assert calculate_tag_similarity(tags1, tags2) == 1.0


def test_tag_similarity_partial():
    """Test similarity of partially overlapping tags."""
    tags1 = ['python', 'web', 'flask']
    tags2 = ['python', 'web', 'django']
    # intersection = 2 (python, web), union = 4 (python, web, flask, django)
    assert calculate_tag_similarity(tags1, tags2) == 0.5


def test_tag_similarity_empty():
    """Test similarity with empty tag lists."""
    assert calculate_tag_similarity([], []) == 0
    assert calculate_tag_similarity(['python'], []) == 0
    assert calculate_tag_similarity([], ['python']) == 0


def test_parse_project_tags_from_json():
    """Test parsing tags from JSON string."""
    tags_json = '["python", "web", "api"]'
    result = parse_project_tags(tags_json)
    assert result == ["python", "web", "api"]


def test_parse_project_tags_from_list():
    """Test parsing tags from list."""
    tags_list = ["python", "web", "api"]
    result = parse_project_tags(tags_list)
    assert result == ["python", "web", "api"]


def test_parse_project_tags_invalid_json():
    """Test parsing invalid JSON returns empty list."""
    result = parse_project_tags('invalid json')
    assert result == []


def test_parse_project_tags_none():
    """Test parsing None returns empty list."""
    result = parse_project_tags(None)
    assert result == []
