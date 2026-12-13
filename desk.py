"""Compatibility entry point for bounty.desk."""

from bounty.desk import build_bootstrap, main, make_handler, serve

__all__ = ["build_bootstrap", "main", "make_handler", "serve"]


if __name__ == "__main__":
    main()
