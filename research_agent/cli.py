#!/usr/bin/env python3
"""Command-line interface for the research agent."""

import argparse
import asyncio
import json
import os
import sys
from typing import Optional

from .config import get_config, PRESETS
from .main import create_research_agent, run_research


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Research Agent - Systematic research using AI agents",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic research query
  research-agent "What factors predict speciation rates in island populations?"

  # Use a preset configuration
  research-agent --preset thorough "What is the relationship between X and Y?"

  # Custom settings
  research-agent --max-papers 100 --max-iterations 30 "Research question here"

  # Interactive mode
  research-agent --interactive

Presets:
  quick       - Fast exploration (20 papers, 10 iterations)
  thorough    - Comprehensive analysis (100 papers, 30 iterations)
  exploratory - Creative hypothesis generation (30 papers, higher temperature)
        """
    )

    parser.add_argument(
        "question",
        nargs="?",
        help="Research question to investigate"
    )

    parser.add_argument(
        "--preset",
        choices=list(PRESETS.keys()),
        help="Use a preset configuration"
    )

    parser.add_argument(
        "--max-papers",
        type=int,
        help="Maximum number of papers to review"
    )

    parser.add_argument(
        "--max-iterations",
        type=int,
        help="Maximum iterations for hypothesis refinement"
    )

    parser.add_argument(
        "--confidence-threshold",
        type=float,
        help="Minimum confidence threshold for hypotheses (0-1)"
    )

    parser.add_argument(
        "--model",
        default="anthropic:claude-sonnet-4-5",
        help="Model to use for orchestrator"
    )

    parser.add_argument(
        "--db-url",
        help="PostgreSQL URL for persistent storage"
    )

    parser.add_argument(
        "--data-source",
        action="append",
        dest="data_sources",
        help="Path to user-provided data file (can be specified multiple times)"
    )

    parser.add_argument(
        "--output",
        "-o",
        help="Output file for results (JSON)"
    )

    parser.add_argument(
        "--interactive",
        "-i",
        action="store_true",
        help="Run in interactive mode"
    )

    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Suppress progress output"
    )

    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.1.0"
    )

    args = parser.parse_args()

    # Build configuration
    config_overrides = {}
    if args.max_papers:
        config_overrides["max_papers"] = args.max_papers
    if args.max_iterations:
        config_overrides["max_iterations"] = args.max_iterations
    if args.confidence_threshold:
        config_overrides["confidence_threshold"] = args.confidence_threshold
    if args.model:
        config_overrides["orchestrator_model"] = args.model

    config = get_config(preset=args.preset, **config_overrides)

    # Interactive mode
    if args.interactive:
        run_interactive(config, args)
        return

    # Need a question for non-interactive mode
    if not args.question:
        parser.print_help()
        print("\nError: Research question is required (or use --interactive)")
        sys.exit(1)

    # Setup store if database URL provided
    store = None
    if args.db_url:
        try:
            from langgraph.store.postgres import PostgresStore
            store = PostgresStore(args.db_url)
        except ImportError:
            print("Warning: PostgreSQL support requires langgraph[postgres]")

    # Run research
    try:
        result = asyncio.run(run_research(
            research_question=args.question,
            data_sources=args.data_sources,
            config=config,
            store=store,
            verbose=not args.quiet,
        ))

        # Output results
        if args.output:
            with open(args.output, "w") as f:
                # Convert result to JSON-serializable format
                output_data = {
                    "question": args.question,
                    "config": config.__dict__,
                    "final_message": result["messages"][-1].content if result.get("messages") else None,
                }
                json.dump(output_data, f, indent=2, default=str)
            print(f"\nResults saved to: {args.output}")
        else:
            print("\n" + "=" * 80)
            print("RESEARCH COMPLETE")
            print("=" * 80)
            if result.get("messages"):
                print(result["messages"][-1].content)

    except KeyboardInterrupt:
        print("\nResearch interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\nError during research: {e}")
        if not args.quiet:
            import traceback
            traceback.print_exc()
        sys.exit(1)


def run_interactive(config, args):
    """Run in interactive mode."""
    print("Research Agent - Interactive Mode")
    print("=" * 40)
    print("Type your research question, or 'quit' to exit.")
    print("Type 'help' for available commands.\n")

    while True:
        try:
            user_input = input("Research> ").strip()

            if not user_input:
                continue

            if user_input.lower() in ("quit", "exit", "q"):
                print("Goodbye!")
                break

            if user_input.lower() == "help":
                print_interactive_help()
                continue

            if user_input.lower().startswith("config"):
                print(f"Current config: {config.__dict__}")
                continue

            # Treat input as research question
            print(f"\nStarting research on: {user_input}\n")

            result = asyncio.run(run_research(
                research_question=user_input,
                config=config,
                verbose=True,
            ))

            print("\n" + "=" * 80)
            print("RESEARCH COMPLETE")
            print("=" * 80)
            if result.get("messages"):
                print(result["messages"][-1].content)
            print()

        except KeyboardInterrupt:
            print("\n(Use 'quit' to exit)")
            continue
        except EOFError:
            print("\nGoodbye!")
            break


def print_interactive_help():
    """Print help for interactive mode."""
    print("""
Available commands:
  <question>  - Enter a research question to investigate
  config      - Show current configuration
  help        - Show this help message
  quit        - Exit interactive mode

Tips:
  - Be specific in your research questions
  - The agent will search literature, extract facts, and generate hypotheses
  - Results are saved to the workbench filesystem
""")


if __name__ == "__main__":
    main()
