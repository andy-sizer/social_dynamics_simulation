"""Generate a browser-viewable replay of the deterministic V3 valley/storm run."""

from __future__ import annotations

import argparse
from pathlib import Path

from social_dynamics_simulation.experiments.terrain_environment_scenario_runner import (
    DeterministicScenarioPlan,
    run_deterministic_demo_scenario,
)
from social_dynamics_simulation.ui.ui_scenario_timeline import render_scenario_timeline


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Write a self-contained HTML replay of a V3 demo scenario."
    )
    parser.add_argument(
        "output",
        nargs="?",
        type=Path,
        default=Path("scenario-timeline.html"),
        help="HTML output path (default: scenario-timeline.html)",
    )
    args = parser.parse_args()
    plan = DeterministicScenarioPlan(target_ticks=(2, 5, 8))
    result = run_deterministic_demo_scenario(plan)
    page = render_scenario_timeline(result)
    args.output.write_text(page, encoding="utf-8")
    print(f"Scenario replay written to: {args.output.resolve()}")
    print(f"Run: {result.run_id}; captured tick boundaries: {plan.target_ticks}")
    print("Open the HTML file in a browser. Playback navigates recorded frames only.")


if __name__ == "__main__":
    main()
