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
            "claims/exec_macro_and_earnings.toml",
            "claims/exec_ai_capex_and_rates.toml",
            "claims/exec_curve_and_plumbing.toml",
            "claims/exec_2026_outlook_pillar.toml",
            "notes/executive_summary.md",
            "notes/part1_real_economy.md",
            "notes/part2_edgar_fundamentals.md",
            "notes/part3_rates_and_curve.md",
            "notes/part4_financial_system.md",
            "reports/finm_midterm_report.tex",
        ],
    }


def task_export_tex():
    return {
        "actions": [["chartbook", "export", "tex", "reports/chartbook-values.tex", "--catalog-url", CATALOG_URL]],
        "file_dep": ["chartbook.toml", "claims/exec_macro_and_earnings.toml", "reports/finm_midterm_report.tex"],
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
        "file_dep": ["reports/finm_midterm_report.tex", "reports/chartbook-values.tex", "reports/fact-check.tex"],
        "targets": ["reports/finm_midterm_report.pdf"],
    }


def task_docs():
    return {
        "actions": [["chartbook", "docs", "build", "./docs", "-f"]],
        "file_dep": ["chartbook.toml", "notes/executive_summary.md", "notes/part2_edgar_fundamentals.md"],
        "targets": ["docs/index.html"],
    }
