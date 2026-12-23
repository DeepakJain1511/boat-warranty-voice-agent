"""Put the Bolna web widget into site/index.html.

Usage: python scripts/set_widget.py <pk_widget_key>

The agent ID comes from .env. Both values are public by design. A bn- API key is refused.
"""
import re
import sys

from envfile import ROOT, require

SCRIPT = "https://cdn.jsdelivr.net/gh/bolna-ai/web-call@v3.2.0/dist/bolna-widget.min.js"


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"pk_[A-Za-z0-9_-]{6,}", sys.argv[1]):
        sys.exit("Give the widget key that starts with pk_. Never put a bn- key on the page.")
    agent_id = require("BOLNA_AGENT_ID")
    if not re.fullmatch(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}", agent_id):
        sys.exit("BOLNA_AGENT_ID in .env does not look like an agent ID.")
    page = ROOT / "site" / "index.html"
    widget = (f'<!-- widget:start -->\n'
              f'<bolna-widget agent-id="{agent_id}" public-key="{sys.argv[1]}" variant="pill" color="#de2a2a" heading="Talk to Riya" subheading="Warranty help, English or Hindi"></bolna-widget>\n'
              f'<script src="{SCRIPT}" async></script>\n'
              f'<!-- widget:end -->')
    html, count = re.subn(r"<!-- widget:start -->.*?<!-- widget:end -->", lambda _: widget,
                          page.read_text(encoding="utf-8"), flags=re.S)
    if count != 1:
        sys.exit("Widget markers not found in site/index.html.")
    page.write_text(html, encoding="utf-8")
    print("widget added to site/index.html")


if __name__ == "__main__":
    main()
