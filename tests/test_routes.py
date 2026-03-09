import os
import sys
import pytest

# ensure workspace root is on import path so that `app` can be located
root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root not in sys.path:
    sys.path.insert(0, root)

from app import app


def test_root_shows_landing_page():
    client = app.test_client()
    res = client.get('/')
    assert res.status_code == 200
    assert b"Welcome to SmartSage" in res.data
    assert b"Generate student project ideas" in res.data


def test_generate_page_accessible():
    client = app.test_client()
    res = client.get('/generate')
    assert res.status_code == 200
    assert b"Student Profile & Preferences" in res.data


def test_dashboard_requires_login():
    client = app.test_client()
    res = client.get('/home', follow_redirects=True)
    # should redirect to generate when not logged in
    assert b"Student Profile & Preferences" in res.data
