"""Compatibility entry point for bounty.audit.verify_receipt."""

from bounty.audit.verify_receipt import check, main

__all__ = ["check", "main"]


if __name__ == "__main__":
    main()
