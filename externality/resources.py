from importlib.resources import files


def resource_string(path):
    """Return a UTF-8 package resource as text."""
    normalized = path.lstrip('/')
    return files('externality').joinpath(normalized).read_text(encoding='utf-8')