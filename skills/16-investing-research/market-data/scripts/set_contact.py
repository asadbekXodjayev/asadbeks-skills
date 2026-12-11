"""Save the contact that SEC EDGAR asks automated tools to send.

Run it yourself (it is your decision which contact to disclose to sec.gov):
  python -I set_contact.py "Your Name you@example.com"

The value is stored in ~/.invest-desk/config.json as "sec_user_agent" and is sent only
to sec.gov hosts, in the User-Agent header. The SEC_USER_AGENT environment variable,
when set, overrides the file. Every other setting in the file is kept as it is; a file
that cannot be read as settings is left untouched. Standard library only.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _http  # noqa: E402


def _settings(path):
    """Everything the settings file holds, whatever the value types; {} when there is no file."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return {}
    except OSError as exc:
        raise _http.ConfigError(f"the settings file cannot be read ({type(exc).__name__}): {path}") from None
    try:
        data = json.loads(text)
    except ValueError:
        data = None
    if not isinstance(data, dict):
        # Writing over it would lose whatever it holds.
        raise _http.ConfigError(f"the settings file is not a JSON object; fix or remove it first: {path}")
    return data


def save_contact(value, path=None):
    """Validate the contact and merge it into the settings file. Returns the file path."""
    path = Path(path) if path else _http.home_dir() / "config.json"
    contact = _http.sec_identity({"SEC_USER_AGENT": value}, {})
    if contact is None:
        raise _http.ConfigError("contact is empty")
    config = _settings(path)
    config["sec_user_agent"] = contact
    try:
        _http.write_atomic(path, (json.dumps(config, indent=2) + "\n").encode("utf-8"))
    except OSError as exc:
        raise _http.ConfigError(f"could not write the settings file ({type(exc).__name__}): {path}") from None
    return path


def main(argv=None):
    parser = argparse.ArgumentParser(description="Save the SEC EDGAR contact (name and email).")
    parser.add_argument("contact", help='one line, for example "Your Name you@example.com"')
    parser.add_argument("--config", help="settings file (default ~/.invest-desk/config.json)")
    args = parser.parse_args(argv)
    _http.setup_stdout()
    try:
        path = save_contact(args.contact, args.config)
    except _http.ConfigError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"Saved the SEC contact to {path}. It is sent only to sec.gov.")
    return 0


if __name__ == "__main__":
    sys.exit(_http.guarded(main))
