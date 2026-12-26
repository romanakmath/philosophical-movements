#!/usr/bin/env python3
"""Deterministic $0 signal collector for philosophical-movements.

Stdlib-only. Never modifies tracked repository files and never executes
interactive scripts (e.g. Value-Matrix/Value_Matrix.py). When --run-sims is
passed, simulations run inside a temporary copy of python_simulations/.
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

IMAGE_EXTS = ("*.png", "*.svg", "*.jpg", "*.jpeg")
DEFAULT_SIMS = (
    "sim_draft3_cumulative.py",
    "sim_draft4_decision_forming.py",
    "plot_draft4_depictions.py",
)
SLOW_SIMS = ("sim_draft2_dynamics.py",)

FRESHNESS_PAIRS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("Arxiv-main-scripts/!main.pdf", ("Arxiv-main-scripts/!main.tex",)),
    ("Arxiv-main-scripts/phil_movements_draft1.pdf", ("Arxiv-main-scripts/phil_movements_draft1.tex",)),
    ("Arxiv-main-scripts/phil_movements_draft2.pdf", ("Arxiv-main-scripts/phil_movements_draft2.tex",)),
    ("Arxiv-main-scripts/phil_movements_draft3.pdf", ("Arxiv-main-scripts/phil_movements_draft3.tex",)),
    ("Arxiv-main-scripts/phil_movements_draft4.pdf", ("Arxiv-main-scripts/phil_movements_draft4.tex",)),
    ("python_simulations/draft4_sim_data.json", ("python_simulations/sim_draft4_decision_forming.py",)),
    (
        "python_simulations/draft4_plot_coords.tex",
        ("python_simulations/plot_draft4_depictions.py", "python_simulations/draft4_sim_data.json"),
    ),
)

_LOG_WARN_RE = re.compile(
    r"(LaTeX Warning:|Package\s+\S+\s+Warning:|Undefined control sequence"
    r"|Citation\s+.+\s+undefined|Reference\s+.+\s+undefined|Missing character:|^! )"
)
_BLG_WARN_COUNT_RE = re.compile(r"warning\$\s*--\s*(\d+)")
_IMG_EXT_IN_CODE_RE = re.compile(r"""(?i)\.(?:png|svg)(?:["'\s)}\]]|$)""")


def _run_cmd(cmd: list[str], *, cwd: Path, timeout: int = 20) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return proc.returncode, proc.stdout, proc.stderr
    except FileNotFoundError:
        return 127, "", f"missing binary: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", f"timeout after {timeout}s"


def _git_last_commit_ts(repo_root: Path, rel_path: str) -> tuple[int | None, str]:
    rc, out, _ = _run_cmd(["git", "log", "-1", "--format=%ct", "--", rel_path], cwd=repo_root)
    if rc == 0 and out.strip().isdigit():
        return int(out.strip()), "git"
    p = repo_root / rel_path
    if p.is_file():
        return int(p.stat().st_mtime), "mtime"
    return None, "missing"


def _check_python_syntax(repo_root: Path) -> dict[str, Any]:
    checked: list[str] = []
    errors: list[dict[str, Any]] = []
    for folder in ("python_simulations", "Value-Matrix"):
        base = repo_root / folder
        if not base.is_dir():
            continue
        for py_file in sorted(base.glob("*.py")):
            rel = py_file.relative_to(repo_root).as_posix()
            checked.append(rel)
            try:
                ast.parse(py_file.read_text(encoding="utf-8"), filename=rel)
            except SyntaxError as exc:
                errors.append({"file": rel, "line": exc.lineno or 0, "error": str(exc.msg)})
    return {"checked": len(checked), "files": checked, "errors": errors}


def _resolve_tex_include(arxiv_dir: Path, target: str, kind: str) -> bool:
    raw = target.strip()
    if not raw or "\\" in raw or "#" in raw:
        return True
    if kind == "includegraphics":
        candidates = [raw, f"{raw}.pdf", f"{raw}.png", f"{raw}.svg", f"{raw}.eps", f"{raw}.jpg"]
    else:
        candidates = [raw, f"{raw}.tex"]
    for cand in candidates:
        p = arxiv_dir / cand
        if p.is_file():
            return True
    return False


def _check_latex_static(repo_root: Path) -> dict[str, Any]:
    arxiv_dir = repo_root / "Arxiv-main-scripts"
    docs: list[dict[str, Any]] = []
    hard_issues: list[dict[str, Any]] = []
    if not arxiv_dir.is_dir():
        return {"docs": docs, "hard_issues": hard_issues}

    for tex in sorted(arxiv_dir.glob("*.tex")):
        txt = tex.read_text(encoding="utf-8", errors="ignore")
        labels = set(re.findall(r"\\label\{([^}]+)\}", txt))
        refs = set(re.findall(r"\\(?:eq)?ref\{([^}]+)\}", txt))
        missing_refs = sorted(refs - labels)

        missing_includes: list[str] = []
        for kind, target in re.findall(r"\\(input|include|includegraphics)(?:\[[^\]]*\])?\{([^}]+)\}", txt):
            if not _resolve_tex_include(arxiv_dir, target, kind):
                missing_includes.append(f"{kind}:{target}")

        bibs = [
            b.strip()
            for grp in re.findall(r"\\bibliography\{([^}]+)\}", txt)
            for b in grp.split(",")
            if b.strip()
        ]
        missing_bibs: list[str] = []
        bib_keys: set[str] = set()
        for b in bibs:
            bp = arxiv_dir / (b if b.endswith(".bib") else f"{b}.bib")
            if bp.is_file():
                bib_keys.update(re.findall(r"@\w+\{\s*([^,\s]+)", bp.read_text(encoding="utf-8", errors="ignore")))
            else:
                missing_bibs.append(b)

        cites = {
            c.strip()
            for grp in re.findall(r"\\cite[a-zA-Z*]*(?:\[[^\]]*\])*\{([^}]+)\}", txt)
            for c in grp.split(",")
            if c.strip()
        }
        missing_cites = sorted(cites - bib_keys) if bibs else []

        entry = {
            "file": f"Arxiv-main-scripts/{tex.name}",
            "labels": len(labels),
            "refs": len(refs),
            "cites": len(cites),
            "bibs": bibs,
            "missing_refs": missing_refs,
            "missing_includes": missing_includes,
            "missing_bibs": missing_bibs,
            "missing_cites": missing_cites,
        }
        docs.append(entry)
        for field_name in ("missing_refs", "missing_includes", "missing_bibs", "missing_cites"):
            if entry[field_name]:
                hard_issues.append({"file": entry["file"], "kind": field_name, "items": entry[field_name]})
    return {"docs": docs, "hard_issues": hard_issues}


def _check_latex_logs(repo_root: Path) -> dict[str, Any]:
    arxiv_dir = repo_root / "Arxiv-main-scripts"
    log_warnings: list[dict[str, Any]] = []
    blg_warnings: list[dict[str, Any]] = []
    if not arxiv_dir.is_dir():
        return {"log_warnings": log_warnings, "blg_warnings": blg_warnings}

    for log_path in sorted(arxiv_dir.glob("*.log")):
        rel = f"Arxiv-main-scripts/{log_path.name}"
        lines = log_path.read_text(encoding="utf-8", errors="ignore").splitlines()
        for idx, line in enumerate(lines, start=1):
            if _LOG_WARN_RE.search(line):
                log_warnings.append({"file": rel, "line": idx, "text": line.strip()[:200]})

    for blg_path in sorted(arxiv_dir.glob("*.blg")):
        rel = f"Arxiv-main-scripts/{blg_path.name}"
        txt = blg_path.read_text(encoding="utf-8", errors="ignore")
        for idx, line in enumerate(txt.splitlines(), start=1):
            m = _BLG_WARN_COUNT_RE.search(line)
            if m and int(m.group(1)) > 0:
                blg_warnings.append({"file": rel, "line": idx, "text": line.strip()[:200]})
            elif "I didn't find" in line or "Warning--" in line:
                blg_warnings.append({"file": rel, "line": idx, "text": line.strip()[:200]})

    return {"log_warnings": log_warnings[:60], "blg_warnings": blg_warnings[:40]}


def _check_freshness(repo_root: Path) -> dict[str, Any]:
    dirty_paths: set[str] = set()
    rc, out, _ = _run_cmd(["git", "status", "--porcelain"], cwd=repo_root)
    if rc == 0:
        for line in out.splitlines():
            if len(line) > 3:
                dirty_paths.add(line[3:].strip().strip('"'))

    stale: list[dict[str, Any]] = []
    missing_outputs: list[str] = []
    checked = 0
    for output_rel, source_rels in FRESHNESS_PAIRS:
        out_path = repo_root / output_rel
        if not out_path.is_file():
            missing_outputs.append(output_rel)
            continue
        checked += 1
        out_ts, out_src = _git_last_commit_ts(repo_root, output_rel)
        if out_ts is None:
            continue
        for src_rel in source_rels:
            if not (repo_root / src_rel).is_file():
                continue
            src_ts, src_kind = _git_last_commit_ts(repo_root, src_rel)
            if src_ts is not None and src_ts > out_ts:
                stale.append(
                    {
                        "output": output_rel,
                        "source": src_rel,
                        "source_ts": src_ts,
                        "output_ts": out_ts,
                        "basis": f"{src_kind}_vs_{out_src}",
                    }
                )
            elif src_rel in dirty_paths and output_rel not in dirty_paths:
                stale.append(
                    {
                        "output": output_rel,
                        "source": src_rel,
                        "basis": "uncommitted_source_edit",
                    }
                )
    return {"checked": checked, "missing_outputs": missing_outputs, "stale": stale}


def _check_figure_policy(repo_root: Path) -> dict[str, Any]:
    tracked_images: list[str] = []
    rc, out, _ = _run_cmd(["git", "ls-files", *IMAGE_EXTS], cwd=repo_root)
    if rc == 0:
        tracked_images = [line.strip() for line in out.splitlines() if line.strip()]

    readme = repo_root / "python_simulations" / "README.md"
    readme_text = readme.read_text(encoding="utf-8", errors="ignore") if readme.is_file() else ""
    unlisted_generators: list[str] = []
    sims_dir = repo_root / "python_simulations"
    if sims_dir.is_dir():
        for py_file in sorted(sims_dir.glob("*.py")):
            src = py_file.read_text(encoding="utf-8", errors="ignore")
            writes_image = any(
                _IMG_EXT_IN_CODE_RE.search(line)
                for line in src.splitlines()
                if not line.lstrip().startswith("#")
            )
            if writes_image and py_file.name not in readme_text:
                unlisted_generators.append(f"python_simulations/{py_file.name}")

    return {
        "tracked_images": tracked_images,
        "unlisted_generators": unlisted_generators,
    }


def _run_simulations_isolated(
    repo_root: Path,
    *,
    include_slow: bool,
    timeout_s: int,
) -> list[dict[str, Any]]:
    sims_dir = repo_root / "python_simulations"
    if not sims_dir.is_dir():
        return []
    scripts = list(DEFAULT_SIMS) + (list(SLOW_SIMS) if include_slow else [])
    results: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="phil-mov-sims-") as td:
        work = Path(td) / "python_simulations"
        shutil.copytree(sims_dir, work, ignore=shutil.ignore_patterns("figures", "__pycache__"))
        for name in scripts:
            script_path = work / name
            if not script_path.is_file():
                results.append({"script": name, "ok": False, "rc": 127, "duration_s": 0.0, "error": "missing"})
                continue
            t0 = time.monotonic()
            rc, stdout, stderr = _run_cmd([sys.executable, str(script_path)], cwd=work, timeout=timeout_s)
            dur = round(time.monotonic() - t0, 2)
            tail = (stdout.strip().splitlines() or [""])[-1][:160]
            err = (stderr or "").strip()[:240]
            results.append(
                {
                    "script": name,
                    "ok": rc == 0,
                    "rc": rc,
                    "duration_s": dur,
                    "last_line": tail,
                    "error": err,
                }
            )
    return results


def collect_signals(
    repo_root: Path,
    *,
    run_sims: bool = False,
    include_slow: bool = False,
    sim_timeout_s: int = 180,
) -> dict[str, Any]:
    root = repo_root.resolve()
    py_syntax = _check_python_syntax(root)
    latex_static = _check_latex_static(root)
    latex_logs = _check_latex_logs(root)
    freshness = _check_freshness(root)
    figure_policy = _check_figure_policy(root)
    sim_runs = (
        _run_simulations_isolated(root, include_slow=include_slow, timeout_s=sim_timeout_s)
        if run_sims
        else []
    )

    hard_issues = (
        len(py_syntax["errors"])
        + len(latex_static["hard_issues"])
        + len(figure_policy["tracked_images"])
        + sum(1 for r in sim_runs if not r["ok"])
    )
    warnings = (
        len(latex_logs["log_warnings"])
        + len(latex_logs["blg_warnings"])
        + len(freshness["stale"])
        + len(freshness["missing_outputs"])
        + len(figure_policy["unlisted_generators"])
    )

    return {
        "summary": {
            "hard_issues": hard_issues,
            "warnings": warnings,
            "sims_executed": len(sim_runs),
        },
        "python_syntax": py_syntax,
        "latex_static": latex_static,
        "latex_logs": latex_logs,
        "artifact_freshness": freshness,
        "figure_policy": figure_policy,
        "simulation_runs": sim_runs,
    }


def main(argv: list[str] | None = None) -> int:
    default_repo = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Deterministic $0 collector for philosophical-movements")
    parser.add_argument("--repo", type=Path, default=default_repo)
    parser.add_argument("--run-sims", action="store_true", help="Run simulations in a temporary copy")
    parser.add_argument("--include-slow", action="store_true", help="Also run sim_draft2_dynamics.py (~70s)")
    parser.add_argument("--sim-timeout-s", type=int, default=180)
    parser.add_argument("--out", type=Path, default=None, help="Optional path to write JSON report")
    parser.add_argument("--strict", action="store_true", help="Exit 1 when hard_issues > 0")
    args = parser.parse_args(argv)

    payload = collect_signals(
        args.repo,
        run_sims=args.run_sims,
        include_slow=args.include_slow,
        sim_timeout_s=args.sim_timeout_s,
    )
    rendered = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.expanduser().write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    if args.strict and payload["summary"]["hard_issues"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
