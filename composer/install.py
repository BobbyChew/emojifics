"""Shim: python -m composer.install  (same as python -m emojifics install)."""

from emojifics.install import install, main

__all__ = ["install", "main"]


if __name__ == "__main__":
    raise SystemExit(main())
