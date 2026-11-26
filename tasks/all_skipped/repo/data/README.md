`golden.jsonl` holds reference quotes from the carrier's rate service, one JSON object
per line: `{"zone": "eu", "weight_g": 600, "cents": 1500}`. It is not committed;
generate it with `python scripts/fetch_golden.py`.
