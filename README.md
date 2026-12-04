# Portfolio QA smoke test

This is a fictional, public portfolio example using Python and Playwright. It
only tests michalrejmerqa.pl, checks shortcut targets and mobile width, and
validates synthetic contact field values without sending a message. The GitHub
Actions workflow runs on demand and records the actual result in report.json.

Run locally with Python 3.12:
```sh
python -m pip install playwright==1.64.1
python -m playwright install chromium --only-shell
python run_checks.py
```
