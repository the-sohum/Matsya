# FILE:                  backend/tests/__init__.py
# PURPOSE:               Test suite package marker for pytest discovery across all 5 Hackathon Tracks.
# FEATURES:              Automated verification for F1-F26
# TECH:                  pytest, pytest-asyncio.
# CONTENTS TO IMPLEMENT:
#   - Empty package marker (or test helper exports if needed).
# INPUTS:                Discovered by `pytest` from `backend/pyproject.toml` (`testpaths = ["tests"]`).
# OUTPUTS:               None.
# CONNECTS TO:           backend/tests/conftest.py, Makefile (`test` target).
# DATA NOTES:            None.
# GOTCHAS:               Keep tests isolated from real external APIs (Meta, Bhashini, Anthropic, INCOIS, IMD, Copernicus, MOSDAC).
# TODO:                  1) Leave empty or expose shared test constants only when implementation begins.
