pc_growth_skills
================

Quickstart
----------

Install dependencies:

    uv sync

Run the demo:

    uv run python -m pc_growth_skills

Expected JSON output
--------------------

    {"growth_rate_bps": 500, "cac_cents": 1000, "roi_percentage": 50}

Run a single use case test:

    uv run pytest tests/test_use_case_scenarios.py -q -k "ac1"