"""Compatibility entry point for bounty.math500.vsr_data."""

from bounty.math500.vsr_data import BUNDLE, SOURCES, build, covered, main, sha

__all__ = ["BUNDLE", "SOURCES", "build", "covered", "main", "sha"]


if __name__ == "__main__":
    main()
