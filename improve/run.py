#!/usr/bin/env python3
"""Thin runner for philosophical-movements using a sibling towards-self-improvement checkout.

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

if str(IMPROVE_DIR) not in sys.path:
    sys.path.insert(0, str(IMPROVE_DIR))

from collect import collect_signals  # noqa: E402


def _attach_tsi_engine() -> Path:
    env_override = os.environ.get("TSI_DIR", "").strip()
    tsi_dir = Path(env_override).expanduser().resolve() if env_override else (REPO_ROOT.parent / "towards-self-improvement").resolve()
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run improve/rsi loops for philosophical-movements")
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    parser.add_argument("--agent", choices=("improve", "rsi", "all"), default="all")
    parser.add_argument("--mode", choices=("auto", "deep"), default="auto")
    parser.add_argument("--force", action="store_true", help="Bypass schedule/hash gates")
    parser.add_argument("--dry-run", action="store_true", help="Collect signals and preview without calling LLMs or writing files")
    parser.add_argument("--run-sims", action="store_true", help="Run simulations in a temp copy via collect.py")
    parser.add_argument("--include-slow", action="store_true", help="Include sim_draft2_dynamics.py (~70s) when --run-sims is set")
    parser.add_argument("--fetch", action="store_true", help="Fetch target_ref remote when target_ref contains '/'")
    args = parser.parse_args(argv)

    tsi_dir = _attach_tsi_engine()

    from tsi.agents import iso_week_info, load_composed_prompt, run_improve, run_rsi
    from tsi.collector import collect_improve_git_delta, collect_rsi_telemetry, git_target_info
    from tsi.config import load_core_config
    from tsi.models import atomic_write_json, atomic_write_text, load_backlog_doc, load_state, render_backlog_doc
    from tsi.publisher import apply_improve_outputs, apply_rsi_outputs
    from tsi.runner import run_pi_agent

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
    rsi_telemetry = collect_rsi_telemetry(cfg, date_label=date_label)

    snapshot: dict[str, Any] = {
        "date_label": date_label,
        "target": target,
        "deployed": {},
        "improve_git": improve_git,
        "domain_signals": domain_signals,
        "rsi": rsi_telemetry,
    }

    if args.dry_run:
        _, improve_phash = load_composed_prompt("improve", override_dir=cfg.prompts_override_dir)
        _, rsi_phash = load_composed_prompt("rsi", override_dir=cfg.prompts_override_dir)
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
            "backlog_tasks": len(backlog_doc.items),
            "domain_signals_summary": domain_signals.get("summary", {}),
            "rsi_manifests_count": rsi_telemetry.get("manifests_count", 0),
            "rsi_anomalies": rsi_telemetry.get("anomalies", []),
            "prompt_hashes": {"improve": improve_phash, "rsi": rsi_phash},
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
    run_errors: list[str] = []
    outputs: dict[str, Any] = {}
    wanted = ("improve", "rsi") if args.agent == "all" else (args.agent,)

    if "improve" in wanted:
        res = run_improve(
            cfg,
            _runner,
            snapshot=snapshot,
            tasks=backlog_doc.items,
            state=state,
            mode=args.mode,
            force=args.force,
        )
        agents_manifest["improve"] = res.to_manifest()
        if not res.ok:
            run_errors.append(f"improve: {res.error}")
        elif not res.short_circuited:
            outputs["improve"] = apply_improve_outputs(
                cfg=cfg,
                reports_dir=cfg.reports_dir,
                tasks=backlog_doc.items,
                parsed=res.parsed,
                state=state,
                date_label=date_label,
                week_id=week_id,
                now_ms=now_ms,
            )

    if "rsi" in wanted:
        res = run_rsi(
            cfg,
            _runner,
            snapshot=snapshot,
            tasks=backlog_doc.items,
            state=state,
            mode=args.mode,
            force=args.force,
        )
        agents_manifest["rsi"] = res.to_manifest()
        if not res.ok:
            run_errors.append(f"rsi: {res.error}")
        elif not res.short_circuited:
            outputs["rsi"] = apply_rsi_outputs(
                cfg=cfg,
                reports_dir=cfg.reports_dir,
                tasks=backlog_doc.items,
                parsed=res.parsed,
                state=state,
                date_label=date_label,
                week_id=week_id,
                now_ms=now_ms,
            )

    status = "error" if run_errors else "ok"
    if target.get("target_sha") and not run_errors:
        state.setdefault("watermarks", {})["last_commit_sha"] = target["target_sha"]
    state.setdefault("pipeline_status", {}).update(
        {
            "last_status": status,
            "last_success_date": date_label if not run_errors else state.get("pipeline_status", {}).get("last_success_date", ""),
        }
    )

    if outputs:
        atomic_write_text(backlog_path, render_backlog_doc(backlog_doc, project_name=cfg.project_name))
    atomic_write_json(state_path, state)

    manifest = {
        "run_id": run_id,
        "date_label": date_label,
        "week_id": week_id,
        "target_sha": target.get("target_sha", ""),
        "dry_run": False,
        "status": status,
        "run_errors": run_errors,
        "delta": {
            "new_count": sum(len(v.get("new_tasks", [])) for v in outputs.values()),
            "regressed_count": 0,
            "verified_count": 0,
        },
        "agents": agents_manifest,
        "outputs": outputs,
    }
    atomic_write_json(cfg.reports_dir / "runs" / run_id / "manifest.json", manifest)
    print(json.dumps(manifest, indent=2, sort_keys=True))
    return 1 if run_errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
