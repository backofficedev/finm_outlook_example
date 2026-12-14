from pathlib import Path
import shutil
import subprocess
import sys

CATALOG_URL = "http://127.0.0.1:18767/catalog-site"
DOIT_CONFIG = {"backend": "sqlite3", "dep_file": "./.doit-db.sqlite", "verbosity": 2}
ROOT = Path(__file__).resolve().parent


def task_pin():
    return {"actions": ["chartbook pin"], "targets": ["chartbook.lock"]}


def task_results():
    return {
        "actions": [[sys.executable, "src/build_report.py"]],
        "file_dep": ["src/build_report.py", "chartbook.lock"],
        "targets": [
            "claims/exec_macro_tension.toml",
            "claims/exec_consumer_squeeze.toml",
            "claims/exec_housing_fiscal_drag.toml",
            "claims/exec_equity_concentration.toml",
            "claims/exec_vol_and_style.toml",
            "claims/exec_rates_and_curve.toml",
            "claims/exec_credit_outperformance.toml",
            "claims/exec_system_plumbing.toml",
            "tables/key_indicators_dashboard.csv",
            "_output/key_indicators_dashboard.tex",
            "_output/outlook_scorecard.html",
            "_output/outlook_scorecard.png",
        ],
    }


def task_export_tex():
    return {
        "actions": [["chartbook", "export", "tex", "reports/chartbook-values.tex", "--catalog-url", CATALOG_URL]],
        "file_dep": ["chartbook.toml", "tables/key_indicators_dashboard.csv", "claims/exec_macro_tension.toml"],
        "targets": ["reports/chartbook-values.tex"],
    }


def task_fact_check():
    def _ensure_placeholder():
        fc = ROOT / "reports" / "fact-check.tex"
        if not fc.exists():
            fc.write_text("", encoding="utf-8", newline="\n")

    return {
        "actions": [_ensure_placeholder, [
            "chartbook", "claims", "check-tex",
            "--appendix", "reports/fact-check.tex",
            "--appendix", "reports/fact-check.xlsx",
            "--catalog-url", CATALOG_URL,
        ]],
        "file_dep": ["reports/finm_midterm_report.tex", "reports/chartbook-values.tex"],
        "targets": ["reports/fact-check.tex", "reports/fact-check.xlsx"],
    }


def task_paper_pdf():
    def _compile():
        xelatex = shutil.which("xelatex")
        if not xelatex:
            return
        for _ in range(2):
            subprocess.run([xelatex, "-interaction=nonstopmode", "-halt-on-error", "finm_midterm_report.tex"], cwd=ROOT / "reports", check=True)

    return {
        "actions": [_compile],
        "file_dep": ["reports/finm_midterm_report.tex", "reports/chartbook-values.tex", "reports/fact-check.tex", "_output/outlook_scorecard.png"],
        "targets": ["reports/finm_midterm_report.pdf"],
    }


def task_docs():
    return {
        "actions": [["chartbook", "docs", "build", "./docs", "-f"]],
        "file_dep": ["chartbook.toml", "notes/executive_summary.md", "_output/outlook_scorecard.html"],
        "targets": ["docs/index.html"],
    }
