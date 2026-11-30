cd /mnt/d/github/acc/python
find . -type d -name __pycache__ -exec rm -rf {} +
find . -name '*.pyc' -delete
rm -rf .pytest_cache .mypy_cache .ruff_cache
pip cache purge