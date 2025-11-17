#!/usr/bin/env python3
import sys
from agent import run_agent


def main() -> None:
    # Task can come from CLI args or interactive input
    if len(sys.argv) > 1:
        goal = " ".join(sys.argv[1:]).strip()
    else:
        goal = input("Describe the task for Baymax:\n> ").strip()

    if not goal:
        print("No task provided. Exiting.")
        return

    run_agent(goal)


if __name__ == "__main__":
    main()
