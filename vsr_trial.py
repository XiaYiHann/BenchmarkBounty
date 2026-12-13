"""Compatibility entry point for bounty.orders.vsr_trial."""

from bounty.orders.vsr_trial import brief, execute, main

__all__ = ["brief", "execute", "main"]


if __name__ == "__main__":
    main()
