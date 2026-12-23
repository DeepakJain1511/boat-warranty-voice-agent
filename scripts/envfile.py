"""Read .env without ever printing its values."""
import pathlib
import ssl
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load():
    path = ROOT / ".env"
    values = {}
    if not path.exists():
        return values
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        values[key.strip()] = value.strip().strip('"').strip("'")
    return values


def require(name):
    value = load().get(name, "")
    if name == "MESA_API_KEY" and value.lower().startswith("bearer "):
        value = value[7:].strip()
    if not value:
        sys.exit(f"{name} is empty in .env. Fill it in and save the file.")
    return value


def tls_context():
    """Verify HTTPS against certifi's current bundle; some Windows stores hold an expired chain."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        return ssl.create_default_context()
