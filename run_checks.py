import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import sync_playwright

from portfolio_case import check_portfolio


def main():
    language = os.environ.get("TEST_LANGUAGE", "pl")
    if language not in {"pl", "en"}:
        raise ValueError("Invalid portfolio language")
    report = {"version": 1, "language": language,
              "ran_at": datetime.now(timezone.utc).isoformat()}
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(timeout=15000)
            try:
                items = check_portfolio(browser, "https://michalrejmerqa.pl", language)
            finally:
                browser.close()
        report.update(checks=items, status="completed")
    except Exception:
        report.update(checks=[], status="error")
    raw = json.dumps(report, ensure_ascii=False)
    Path("report.json").write_text(raw, encoding="utf-8")
    print(raw)
    callback_token = os.environ.get("PORTFOLIO_REPORT_TOKEN")
    if callback_token and os.environ.get("GITHUB_RUN_ID") and os.environ.get("PORTFOLIO_REQUEST_ID"):
        report["request_id"] = os.environ["PORTFOLIO_REQUEST_ID"]
        report["run_id"] = os.environ["GITHUB_RUN_ID"]
        request = Request(
            "https://michalrejmerqa.pl/api/portfolio-qa/report",
            data=json.dumps(report).encode("utf-8"),
            headers={"Authorization": "Bearer " + callback_token,
                     "Content-Type": "application/json"},
            method="POST",
        )
        with urlopen(request, timeout=15) as response:
            if response.status not in (200, 202, 204):
                raise RuntimeError("Report delivery was not confirmed")
    return int(report["status"] != "completed" or not all(item["ok"] for item in report["checks"]))


if __name__ == "__main__":
    raise SystemExit(main())
