# dummy dotenv for tests and lightweight local runs
# implements minimal interface expected by Flask & project code

def load_dotenv(path=None, **kwargs):
    """No-op loader, environment variables should be set externally."""
    return None


def find_dotenv(filename=".env", usecwd=False, raise_error_if_not_found=False):
    """Stub that mimics python-dotenv's find_dotenv signature.

    Always returns empty string to indicate file not found, which
    lets Flask skip loading without raising an exception.
    """
    return ""

