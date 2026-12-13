"""Compatibility entry point for bounty.orders.competition."""

from bounty.orders.competition import compete, main, proposals, result

__all__ = ["compete", "main", "proposals", "result"]


if __name__ == "__main__":
    main()
