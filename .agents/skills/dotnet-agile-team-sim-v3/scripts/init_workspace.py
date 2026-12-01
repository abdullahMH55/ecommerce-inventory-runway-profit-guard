#!/usr/bin/env python3
"""Scaffold the docs/agile/ workspace for dotnet-agile-team-sim inside any .NET repository."""

from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path
import sys


TEMPLATE_FILES = [
    "SPRINT_STATUS.md",
    "REQUIREMENTS.md",
    "ARCHITECTURE.md",
    "BACKLOG.md",
]

SUBDIRECTORIES = [
    "adrs",
    "bugs",
    "postmortems",
    "interview-debriefs",
]


def render_template(raw: str, replacements: dict[str, str]) -> str:
    rendered = raw
    for placeholder, value in replacements.items():
        rendered = rendered.replace(placeholder, value)
    return rendered


def init_workspace(
    target_repo: Path,
    project_name: str,
    tech_stack: str,
    architecture: str,
    seniority_mode: str,
    force: bool,
) -> int:
    skill_root = Path(__file__).resolve().parent.parent
    templates_dir = skill_root / "templates"
    if not templates_dir.is_dir():
        print(f"Error: templates directory not found at {templates_dir}", file=sys.stderr)
        return 1

    agile_root = target_repo / "docs" / "agile"
    agile_root.mkdir(parents=True, exist_ok=True)

    for subdir in SUBDIRECTORIES:
        subdir_path = agile_root / subdir
        subdir_path.mkdir(parents=True, exist_ok=True)
        gitkeep = subdir_path / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.write_text("", encoding="utf-8")

    replacements = {
        "{{PROJECT_NAME}}": project_name,
        "{{TECH_STACK}}": tech_stack,
        "{{ARCHITECTURE}}": architecture,
        "{{SENIORITY_MODE}}": seniority_mode,
        "{{DATE}}": date.today().isoformat(),
    }

    created: list[str] = []
    skipped: list[str] = []

    for filename in TEMPLATE_FILES:
        src = templates_dir / filename
        dst = agile_root / filename
        if dst.exists() and not force:
            skipped.append(str(dst.relative_to(target_repo)))
            continue
        content = render_template(src.read_text(encoding="utf-8"), replacements)
        dst.write_text(content, encoding="utf-8")
        created.append(str(dst.relative_to(target_repo)))

    adr_template_src = templates_dir / "ADR-TEMPLATE.md"
    adr_template_dst = agile_root / "adrs" / "ADR-TEMPLATE.md"
    if adr_template_src.is_file() and (force or not adr_template_dst.exists()):
        adr_template_dst.write_text(adr_template_src.read_text(encoding="utf-8"), encoding="utf-8")
        created.append(str(adr_template_dst.relative_to(target_repo)))
    elif adr_template_dst.exists():
        skipped.append(str(adr_template_dst.relative_to(target_repo)))

    print(f"Initialized Agile workspace for '{project_name}' at: {agile_root}")
    if created:
        print("Created/Updated:")
        for item in created:
            print(f"  + {item}")
    if skipped:
        print("Skipped (already exists; pass --force to overwrite):")
        for item in skipped:
            print(f"  - {item}")

    print("\nNext step: Start your session with:")
    print(f'  [PO] [Tech Lead] Start Sprint 0 Kickoff for {project_name}.')
    return 0


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scaffold docs/agile/ workspace files for dotnet-agile-team-sim."
    )
    parser.add_argument(
        "--project",
        required=True,
        help="Name of your .NET project (e.g., InventoryProfitGuard).",
    )
    parser.add_argument(
        "--stack",
        default="ASP.NET Core (.NET 9), EF Core, PostgreSQL, Redis, xUnit",
        help="Primary technology stack.",
    )
    parser.add_argument(
        "--arch",
        default="Clean Architecture (Modular Monolith)",
        help="Architectural style.",
    )
    parser.add_argument(
        "--seniority",
        choices=["Junior", "Mid", "Senior"],
        default="Mid",
        help="Simulation strictness and coaching level (default: Mid).",
    )
    parser.add_argument(
        "--target",
        default=".",
        help="Path to the target .NET repository root (default: current directory).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing markdown files inside docs/agile/.",
    )
    return parser.parse_args(argv)


if __name__ == "__main__":
    args = parse_args(sys.argv[1:])
    raise SystemExit(
        init_workspace(
            target_repo=Path(args.target).resolve(),
            project_name=args.project,
            tech_stack=args.stack,
            architecture=args.arch,
            seniority_mode=args.seniority,
            force=args.force,
        )
    )
