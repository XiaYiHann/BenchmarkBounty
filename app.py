"""Streamlit entry point. Run with ./start.sh --legacy."""

from runpy import run_module

run_module("legacy.app", run_name="__main__")
