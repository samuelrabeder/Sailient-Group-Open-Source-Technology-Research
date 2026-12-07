"""Support running the installed package with python -m sailient."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
