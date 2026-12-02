"""Shim: python -m composer.compose still works."""

from emojifics.compose import compose, print_examples

__all__ = ["compose"]


if __name__ == "__main__":
    print_examples()
