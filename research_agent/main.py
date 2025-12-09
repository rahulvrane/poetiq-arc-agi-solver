"""Main entry point for the research agent system."""

import json
import os
from typing import Optional, Any
from datetime import datetime

from .config import ResearchConfig, get_config
from .prompts import ORCHESTRATOR_SYSTEM_PROMPT
from .subagents import ALL_SUBAGENTS
from .tools import semantic_scholar_search, python_sandbox


def create_research_agent(
    research_question: str,
    config: Optional[ResearchConfig] = None,
    store: Optional[Any] = None,
):
    """
    Create a research orchestrator agent.

    This function creates a Deep Agent configured for systematic research,
    with specialized subagents for literature review, fact extraction,
    statistical analysis, and hypothesis generation.

    Args:
        research_question: The research question to investigate
        config: ResearchConfig with settings (defaults to DEFAULT_CONFIG)
        store: LangGraph store for persistence (defaults to InMemoryStore)

    Returns:
        Configured deep agent ready for invocation

    Example:
        ```python
        from research_agent import create_research_agent

        agent = create_research_agent(
            "What factors predict speciation rates in island bird populations?"
        )

        result = agent.invoke({
            "messages": [{"role": "user", "content": "Begin research"}]
        })
        ```
    """
    # Import deepagents here to allow package to be imported without it installed
    try:
        from deepagents import create_deep_agent
        from deepagents.backends import CompositeBackend, StoreBackend, StateBackend
    except ImportError:
        raise ImportError(
            "deepagents package is required. Install with: pip install deepagents"
        )

    # Use default config if not provided
    if config is None:
        config = get_config()

    # Setup store for persistence
    if store is None:
        try:
            from langgraph.store.memory import InMemoryStore
            store = InMemoryStore()
        except ImportError:
            store = None

    # Configure backend routing
    if store is not None:
        backend = CompositeBackend(
            routes={
                config.workbench_path + "/": StoreBackend(store=store),
            },
            default=StateBackend(),
        )
    else:
        backend = StateBackend()

    # Build system prompt with research question
    system_prompt = ORCHESTRATOR_SYSTEM_PROMPT.format(
        research_question=research_question
    )

    # Configure interrupt points for human-in-the-loop
    interrupt_on = []
    if config.require_approval_for_final_report:
        interrupt_on.append(f"write_file:{config.workbench_path}/reports/final.md")

    # Create the agent
    agent = create_deep_agent(
        model=config.orchestrator_model,
        system_prompt=system_prompt,
        tools=[
            semantic_scholar_search,
            python_sandbox,
        ],
        subagents=ALL_SUBAGENTS,
        backend=backend,
        interrupt_on=interrupt_on if interrupt_on else None,
    )

    return agent


async def run_research(
    research_question: str,
    data_sources: Optional[list[str]] = None,
    config: Optional[ResearchConfig] = None,
    store: Optional[Any] = None,
    verbose: bool = True,
) -> dict:
    """
    Run a complete research workflow.

    This is a convenience function that creates an agent and runs it
    to completion on the given research question.

    Args:
        research_question: The question to investigate
        data_sources: Optional paths to user-provided datasets
        config: ResearchConfig with settings
        store: LangGraph store for persistence
        verbose: Whether to print progress

    Returns:
        Dict with final result including messages and workbench contents

    Example:
        ```python
        import asyncio
        from research_agent import run_research

        result = asyncio.run(run_research(
            "What factors predict speciation rates in island populations?",
            config=get_config("thorough")
        ))
        print(result["messages"][-1].content)
        ```
    """
    if config is None:
        config = get_config()

    if verbose:
        print(f"Starting research on: {research_question}")
        print(f"Config: max_papers={config.max_papers}, max_iterations={config.max_iterations}")

    # Create agent
    agent = create_research_agent(
        research_question=research_question,
        config=config,
        store=store,
    )

    # Build initial message
    initial_message = f"""Please conduct systematic research on the following question:

{research_question}

Configuration:
- Maximum papers to review: {config.max_papers}
- User-provided data sources: {data_sources or 'None'}

Begin with Phase 1: Literature Foundation. Use write_todos to create your research plan.
"""

    # Run agent
    if verbose:
        print("Running research agent...")

    result = agent.invoke({
        "messages": [{"role": "user", "content": initial_message}]
    })

    if verbose:
        print("Research complete!")

    return result


def initialize_workbench(agent, config: ResearchConfig) -> None:
    """
    Initialize the workbench filesystem structure.

    Creates the directory structure for storing research artifacts.
    """
    directories = [
        f"{config.workbench_path}/library/papers",
        f"{config.workbench_path}/library/searches",
        f"{config.workbench_path}/facts/by_paper",
        f"{config.workbench_path}/facts/by_type",
        f"{config.workbench_path}/tables",
        f"{config.workbench_path}/analyses",
        f"{config.workbench_path}/models",
        f"{config.workbench_path}/hypotheses",
        f"{config.workbench_path}/notes",
        f"{config.workbench_path}/reports",
    ]

    # Create initialization file
    init_content = {
        "initialized_at": datetime.now().isoformat(),
        "config": {
            "max_papers": config.max_papers,
            "max_iterations": config.max_iterations,
            "confidence_threshold": config.confidence_threshold,
        },
        "directories": directories,
    }

    return init_content
