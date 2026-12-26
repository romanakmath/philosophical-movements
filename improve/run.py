#!/usr/bin/env python3
"""Thin runner for philosophical-movements using a sibling towards-self-improvement checkout.

Runs the full 5-agent pipeline in order:
  errors (paper weaknesses & checks) -> summary -> solutions -> improve -> rsi

Never auto-commits or pushes: updated reports are left in improve/reports/ for human review.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

IMPROVE_DIR = Path(__file__).resolve().parent
REPO_ROOT = IMPROVE_DIR.parent
DEFAULT_PROFILE = IMPROVE_DIR / "profile.toml"
ALL_AGENTS = ("errors", "summary", "solutions", "improve", "rsi")

if str(IMPROVE_DIR) not in sys.path:
    sys.path.insert(0, str(IMPROVE_DIR))

from collect import collect_signals  # noqa: E402


def _attach_tsi_engine() -> Path:
    env_override = os.environ.get("TSI_DIR", "").strip()
    tsi_dir = (
        Path(env_override).expanduser().resolve()
        if env_override
        else (REPO_ROOT.parent / "towards-self-improvement").resolve()
    )
    if not (tsi_dir / "tsi" / "__init__.py").is_file():
        raise SystemExit(
            f"towards-self-improvement not found at {tsi_dir}.\n"
            "Clone it side-by-side next to philosophical-movements, or set TSI_DIR=/path/to/checkout."
        )
    if str(tsi_dir) not in sys.path:
        sys.path.insert(0, str(tsi_dir))
    return tsi_dir


def _now_in_tz(tz_name: str) -> datetime:
    try:
        tz = ZoneInfo(tz_name)
    except Exception:
        tz = ZoneInfo("UTC")
    return datetime.now(tz)


def _signals_to_review_inputs(domain_signals: dict[str, Any], *, compute_fp) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    """Map collect.py $0 findings into tsi's errors/logs/stats snapshot shape."""
    events: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []

    for err in domain_signals.get("python_syntax", {}).get("errors", []):
        file_rel = str(err.get("file", ""))
        msg = f"{err.get('error', '')} (line {err.get('line', 0)})"
        events.append(
            {
                "fp": compute_fp("checks", "python_syntax", file_rel, msg),
                "kind": "python_syntax",
                "file": file_rel,
                "line": err.get("line", 0),
                "summary": msg,
            }
        )

    for issue in domain_signals.get("latex_static", {}).get("hard_issues", []):
        file_rel = str(issue.get("file", ""))
        kind = str(issue.get("kind", "latex_static"))
        items = ", ".join(str(x) for x in issue.get("items", []))
        events.append(
            {
                "fp": compute_fp("checks", kind, file_rel, items),
                "kind": kind,
                "file": file_rel,
                "summary": items[:240],
            }
        )

    for img in domain_signals.get("figure_policy", {}).get("tracked_images", []):
        events.append(
            {
                "fp": compute_fp("checks", "tracked_image", str(img)),
                "kind": "tracked_image",
                "file": str(img),
                "summary": "tracked image violates generated-figure policy",
            }
        )

    for sim in domain_signals.get("simulation_runs", []):
        if not sim.get("ok"):
            script = str(sim.get("script", ""))
            detail = str(sim.get("error", "") or f"rc={sim.get('rc')}")
            events.append(
                {
                    "fp": compute_fp("checks", "simulation_failure", script, detail),
                    "kind": "simulation_failure",
                    "file": f"python_simulations/{script}",
                    "summary": detail[:240],
                }
            )

    for w in domain_signals.get("latex_logs", {}).get("log_warnings", []):
        file_rel = str(w.get("file", ""))
        text = str(w.get("text", ""))
        warnings.append(
            {
                "fp": compute_fp("checks", "latex_log_warning", file_rel, text),
                "kind": "latex_log_warning",
                "file": file_rel,
                "line": w.get("line", 0),
                "sample": text[:240],
            }
        )

    for w in domain_signals.get("latex_logs", {}).get("blg_warnings", []):
        file_rel = str(w.get("file", ""))
        text = str(w.get("text", ""))
        warnings.append(
            {
                "fp": compute_fp("checks", "bibtex_warning", file_rel, text),
                "kind": "bibtex_warning",
                "file": file_rel,
                "line": w.get("line", 0),
                "sample": text[:240],
            }
        )

    for st in domain_signals.get("artifact_freshness", {}).get("stale", []):
        out_rel = str(st.get("output", ""))
        src_rel = str(st.get("source", ""))
        basis = str(st.get("basis", ""))
        warnings.append(
            {
                "fp": compute_fp("checks", "stale_artifact", out_rel, src_rel),
                "kind": "stale_artifact",
                "file": out_rel,
                "sample": f"{out_rel} older than {src_rel} ({basis})",
            }
        )

    for missing in domain_signals.get("artifact_freshness", {}).get("missing_outputs", []):
        warnings.append(
            {
                "fp": compute_fp("checks", "missing_output", str(missing)),
                "kind": "missing_output",
                "file": str(missing),
                "sample": f"expected generated output missing: {missing}",
            }
        )

    for gen in domain_signals.get("figure_policy", {}).get("unlisted_generators", []):
        warnings.append(
            {
                "fp": compute_fp("checks", "unlisted_generator", str(gen)),
                "kind": "unlisted_generator",
                "file": str(gen),
                "sample": f"image generator not listed in python_simulations/README.md: {gen}",
            }
        )

    stats = {
        "summary": domain_signals.get("summary", {}),
        "python_files_checked": domain_signals.get("python_syntax", {}).get("checked", 0),
        "latex_docs_checked": len(domain_signals.get("latex_static", {}).get("docs", [])),
        "freshness_pairs_checked": domain_signals.get("artifact_freshness", {}).get("checked", 0),
        "simulations_run": len(domain_signals.get("simulation_runs", [])),
    }
    return events, warnings, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run 5-agent review pipeline for philosophical-movements")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    parser.add_argument("--agent", choices=("all", *ALL_AGENTS), default="all")
    parser.add_argument("--mode", choices=("auto", "deep"), default="auto")
    parser.add_argument("--force", action="store_true", help="Bypass schedule/hash gates")
    parser.add_argument("--dry-run", action="store_true", help="Collect signals and preview without calling LLMs or writing files")
    parser.add_argument("--run-sims", action="store_true", help="Run simulations in a temp copy via collect.py")
    parser.add_argument("--include-slow", action="store_true", help="Include sim_draft2_dynamics.py (~70s) when --run-sims is set")
    parser.add_argument("--fetch", action="store_true", help="Fetch target_ref remote when target_ref contains '/'")
    args = parser.parse_args(argv)

    tsi_dir = _attach_tsi_engine()

    from tsi.agents import (
        iso_week_info,
        load_composed_prompt,
        run_errors,
        run_improve,
        run_rsi,
        run_solutions,
        run_summary,
    )
    from tsi.collector import collect_improve_git_delta, collect_rsi_telemetry, git_target_info
    from tsi.config import load_core_config
    from tsi.models import (
        DEFAULT_VALID_SRCS,
        atomic_write_json,
        atomic_write_text,
        load_backlog_doc,
        load_state,
        render_backlog_doc,
    )
    from tsi.publisher import (
        apply_errors_patch,
        apply_improve_outputs,
        apply_rsi_outputs,
        apply_solutions_outputs,
        write_stance_doc,
    )
    from tsi.runner import run_pi_agent
    from tsi.scrub import compute_fingerprint

    cfg = load_core_config(args.profile)
    now = _now_in_tz(cfg.timezone_name)
    date_label = now.strftime("%Y-%m-%d")
    run_id = now.strftime("%Y-%m-%dT%H%M%S")
    now_ms = int(now.timestamp() * 1000)
    week_id, _ = iso_week_info(date_label)

    backlog_path = cfg.reports_dir / "tasks" / "BACKLOG.md"
    state_path = cfg.reports_dir / "tasks" / "state.json"
    state = load_state(state_path)
    backlog_doc = load_backlog_doc(backlog_path, state)
    tasks = backlog_doc.items

    target = git_target_info(
        cfg,
        last_commit_sha=str(state.get("watermarks", {}).get("last_commit_sha", "")),
        fetch=(args.fetch and "/" in cfg.target_ref),
    )
    improve_git = collect_improve_git_delta(
        cfg,
        last_audit_sha=str(state.get("last_artifacts", {}).get("improve_sha", "")),
        target_sha=str(target.get("target_sha", "")),
    )
    domain_signals = collect_signals(
        cfg.target_repo_dir,
        run_sims=args.run_sims,
        include_slow=args.include_slow,
    )
    review_events, review_warnings, review_stats = _signals_to_review_inputs(
        domain_signals, compute_fp=compute_fingerprint
    )
    rsi_telemetry = collect_rsi_telemetry(cfg, date_label=date_label, prompts_dir=cfg.prompts_override_dir)

    snapshot: dict[str, Any] = {
        "date_label": date_label,
        "target": target,
        "deployed": {},
        "errors": {"source": "checks", "events": review_events, "error": ""},
        "logs": {"entries": review_warnings},
        "error_stats_all": review_stats,
        "improve_git": improve_git,
        "domain_signals": domain_signals,
        "rsi": rsi_telemetry,
    }

    if args.dry_run:
        prompt_hashes = {
            name: load_composed_prompt(
                name,
                override_dir=cfg.prompts_override_dir,
                rubric_file=cfg.rubric_file_for(name),
            )[1]
            for name in ALL_AGENTS
        }
        preview = {
            "dry_run": True,
            "tsi_dir": str(tsi_dir),
            "project": cfg.project_name,
            "date_label": date_label,
            "week_id": week_id,
            "target_sha": target.get("target_sha_short", ""),
            "target_error": target.get("error", ""),
            "improve_git_commits": len(improve_git.get("commits", [])),
            "improve_git_changed_files": len(improve_git.get("changed_files", [])),
            "backlog_tasks": len(tasks),
            "domain_signals_summary": domain_signals.get("summary", {}),
            "review_events_count": len(review_events),
            "review_warnings_count": len(review_warnings),
            "rubric_files": dict(cfg.rubric_files),
            "rsi_manifests_count": rsi_telemetry.get("manifests_count", 0),
            "rsi_anomalies": rsi_telemetry.get("anomalies", []),
            "prompt_hashes": prompt_hashes,
            "reports_dir": str(cfg.reports_dir),
        }
        print(json.dumps(preview, indent=2, sort_keys=True))
        return 0

    def _runner(agent: str, model: str, system_prompt: str, user_prompt: str, cwd: Path | None):
        return run_pi_agent(
            cfg,
            agent=agent,
            model=model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            cwd=cwd,
            tools="read",
        )

    agents_manifest: dict[str, Any] = {}
    errors_list: list[str] = []
    backlog_dirty = False
    delta_summary: dict[str, Any] = {
        "new_tasks": [],
        "regressions": [],
        "verified_fixed": [],
        "updated_ids": [],
        "overflow_new": [],
        "notes": [],
        "phase1_count": 0,
        "phase2_count": 0,
    }
    sol_summary: dict[str, Any] = {"written": [], "marked_stale": []}
    improve_summary: dict[str, Any] = {}
    rsi_summary: dict[str, Any] = {}
    top_ids: list[str] = []
    wanted = ALL_AGENTS if args.agent == "all" else (args.agent,)

    # Agent 2: paper weaknesses, inconsistencies, and deterministic check triage.
    if "errors" in wanted:
        res = run_errors(cfg, _runner, snapshot=snapshot, tasks=tasks, state=state, force=args.force)
        agents_manifest["errors"] = res.to_manifest()
        if not res.ok:
            errors_list.append(f"errors: {res.error}")
        elif not res.short_circuited:
            delta_summary = apply_errors_patch(
                cfg=cfg,
                tasks=tasks,
                parsed=res.parsed,
                date_label=date_label,
                now_ms=now_ms,
                deployed_sha="",
                latest_error_ms_by_fp={},
                allowed_srcs=DEFAULT_VALID_SRCS,
                default_src="checks",
            )
            agents_manifest["errors"]["phase1_count"] = delta_summary["phase1_count"]
            agents_manifest["errors"]["phase2_count"] = delta_summary["phase2_count"]
            if delta_summary["new_tasks"] or delta_summary["updated_ids"] or delta_summary["regressions"]:
                backlog_dirty = True

    # Agent 1: priority rollup over updated BACKLOG.md.
    if "summary" in wanted:
        res = run_summary(
            cfg, _runner, snapshot=snapshot, tasks=tasks, delta_summary=delta_summary, state=state, force=args.force
        )
        agents_manifest["summary"] = res.to_manifest()
        if not res.ok:
            errors_list.append(f"summary: {res.error}")
        else:
            daily_md = str(res.parsed.get("markdown", "") or "").strip()
            raw_top = res.parsed.get("top_ids")
            if isinstance(raw_top, list):
                top_ids = [str(x).strip() for x in raw_top if str(x).strip()]
            if daily_md:
                atomic_write_text(cfg.reports_dir / "daily" / f"{date_label}.md", daily_md + "\n")

    # Agent 3: revision/proof/fix specs for open p0-p2 tasks (skips auto_spec: no).
    if "solutions" in wanted:
        res = run_solutions(
            cfg, _runner, snapshot=snapshot, tasks=tasks, top_ids=top_ids, state=state, force=args.force
        )
        agents_manifest["solutions"] = res.to_manifest()
        if not res.ok:
            errors_list.append(f"solutions: {res.error}")
        elif not res.short_circuited:
            sol_summary = apply_solutions_outputs(
                reports_dir=cfg.reports_dir,
                tasks=tasks,
                parsed=res.parsed,
                state=state,
                date_label=date_label,
            )
            if sol_summary["written"] or sol_summary["marked_stale"]:
                backlog_dirty = True

    # Agent 4: structural math-parity, reproducibility, LaTeX, simulation, simplicity bets.
    if "improve" in wanted:
        res = run_improve(cfg, _runner, snapshot=snapshot, tasks=tasks, state=state, mode=args.mode, force=args.force)
        agents_manifest["improve"] = res.to_manifest()
        if not res.ok:
            errors_list.append(f"improve: {res.error}")
        elif not res.short_circuited:
            improve_summary = apply_improve_outputs(
                cfg=cfg,
                reports_dir=cfg.reports_dir,
                tasks=tasks,
                parsed=res.parsed,
                state=state,
                date_label=date_label,
                week_id=week_id,
                now_ms=now_ms,
            )
            if improve_summary["new_tasks"] or improve_summary["updated_ids"]:
                backlog_dirty = True

    # Agent 5: propose-only RSI & review-loop watchdog.
    if "rsi" in wanted:
        res = run_rsi(
            cfg,
            _runner,
            snapshot=snapshot,
            tasks=tasks,
            state=state,
            mode=args.mode,
            force=args.force,
            prompts_dir=cfg.prompts_override_dir,
        )
        agents_manifest["rsi"] = res.to_manifest()
        if not res.ok:
            errors_list.append(f"rsi: {res.error}")
        elif not res.short_circuited:
            rsi_summary = apply_rsi_outputs(
                cfg=cfg,
                reports_dir=cfg.reports_dir,
                tasks=tasks,
                parsed=res.parsed,
                state=state,
                date_label=date_label,
                week_id=week_id,
                now_ms=now_ms,
            )
            if rsi_summary["new_tasks"] or rsi_summary["updated_ids"]:
                backlog_dirty = True

    state["task_meta"] = {t.task_id: t.metadata_dict() for t in tasks}
    status = "error" if errors_list else "ok"
    if target.get("target_sha") and not errors_list:
        state.setdefault("watermarks", {})["last_commit_sha"] = target["target_sha"]
    state.setdefault("pipeline_status", {}).update(
        {
            "last_status": status,
            "last_success_date": date_label
            if not errors_list
            else state.get("pipeline_status", {}).get("last_success_date", ""),
        }
    )

    if backlog_dirty:
        atomic_write_text(backlog_path, render_backlog_doc(backlog_doc, project_name=cfg.project_name))
    atomic_write_json(state_path, state)

    total_cost = sum(
        float(m.get("cost_total", 0.0) or 0.0) for m in agents_manifest.values() if isinstance(m, dict)
    )
    stance_rel = write_stance_doc(
        cfg.reports_dir,
        project_name=cfg.project_name,
        tasks=tasks,
        date_label=date_label,
        target_sha=target.get("target_sha", ""),
        deployed_sha="",
        last_run_status=status,
        last_run_cost=total_cost if total_cost > 0 else None,
        run_id=run_id,
    )

    manifest: dict[str, Any] = {
        "run_id": run_id,
        "date_label": date_label,
        "week_id": week_id,
        "target_sha": target.get("target_sha", ""),
        "dry_run": False,
        "status": status,
        "run_errors": errors_list,
        "stance_report": stance_rel,
        "delta": {
            "new_count": len(delta_summary["new_tasks"]),
            "regressed_count": len(delta_summary["regressions"]),
            "verified_count": len(delta_summary["verified_fixed"]),
            "overflow_count": len(delta_summary["overflow_new"]),
            "notes": delta_summary["notes"],
        },
        "solutions": sol_summary,
        "improve": improve_summary,
        "rsi": rsi_summary,
        "agents": agents_manifest,
    }
    atomic_write_json(cfg.reports_dir / "runs" / run_id / "manifest.json", manifest)
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 1 if errors_list else 0


if __name__ == "__main__":
    raise SystemExit(main())
