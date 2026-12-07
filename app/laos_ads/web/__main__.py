# -*- coding: utf-8 -*-
"""Main entry point for running the Laos Ads Intelligence Web MVP: python -m laos_ads.web"""

import argparse
from laos_ads.web.app import start_server

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run Laos Ads Intelligence Web MVP")
    parser.add_argument("--host", default="127.0.0.1", help="Host address (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Port number (default: 8000)")
    args = parser.parse_args()
    start_server(host=args.host, port=args.port)
