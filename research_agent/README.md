# Research Agent

A Deep Agents-based system for systematic research with AI. Built on LangChain Deep Agents, this system coordinates specialized AI agents to conduct literature reviews, extract facts, perform statistical analyses, and generate testable hypotheses.

## Features

- **Literature Discovery**: Search Semantic Scholar, PubMed, and arXiv for relevant papers
- **Fact Extraction**: Extract structured measurements, findings, and methods from papers
- **Data Compilation**: Aggregate facts into analyzable data tables with provenance tracking
- **Statistical Analysis**: Run correlations, regressions, t-tests, and more in a sandboxed environment
- **Model Fitting**: Fit and validate statistical models with proper diagnostics
- **Hypothesis Generation**: Generate novel, testable hypotheses from accumulated evidence
- **Critical Evaluation**: Rigorously critique hypotheses and suggest refinements
- **Report Synthesis**: Produce polished research reports with citations

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    RESEARCH ORCHESTRATOR                         │
│         (Coordinates workflow, manages subagents)                │
└─────────────────────────────────────────────────────────────────┘
                              │
     ┌────────────────────────┼────────────────────────┐
     │                        │                        │
     ▼                        ▼                        ▼
┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐
│Literature│  │  Paper   │  │  Fact    │  │Statistic-│  │  Modeler │
│  Scout   │  │  Reader  │  │ Compiler │  │   ian    │  │          │
└──────────┘  └──────────┘  └──────────┘  └──────────┘  └──────────┘
     │                        │                        │
     ▼                        ▼                        ▼
┌──────────┐  ┌──────────┐  ┌──────────┐
│Hypothesis│  │  Critic  │  │Synthesiz-│
│Generator │  │          │  │    er    │
└──────────┘  └──────────┘  └──────────┘
```

## Installation

```bash
pip install research-agent
```

Or from source:

```bash
git clone https://github.com/poetiq-ai/research-agent.git
cd research-agent
pip install -e .
```

## Quick Start

### Command Line

```bash
# Basic research query
research-agent "What factors predict speciation rates in island populations?"

# Use a preset for thorough analysis
research-agent --preset thorough "What is the relationship between X and Y?"

# Interactive mode
research-agent --interactive
```

### Python API

```python
from research_agent import create_research_agent, run_research, get_config

# Simple usage
result = await run_research(
    "What factors predict speciation rates in island bird populations?"
)
print(result["messages"][-1].content)

# With custom configuration
config = get_config("thorough", max_papers=100)
agent = create_research_agent(
    "What drives variation in immune response across mammals?",
    config=config
)
result = agent.invoke({"messages": [{"role": "user", "content": "Begin research"}]})
```

## Configuration

### Presets

- **quick**: Fast exploration (20 papers, 10 iterations)
- **thorough**: Comprehensive analysis (100 papers, 30 iterations)
- **exploratory**: Creative hypothesis generation (higher temperature)

### Custom Configuration

```python
from research_agent import ResearchConfig

config = ResearchConfig(
    max_papers=50,
    max_iterations=20,
    confidence_threshold=0.7,
    orchestrator_model="anthropic:claude-sonnet-4-5",
)
```

## Subagents

| Agent | Purpose | Model |
|-------|---------|-------|
| literature_scout | Search academic databases | Claude Haiku |
| paper_reader | Extract facts from papers | Claude Sonnet |
| fact_compiler | Build data tables | Claude Sonnet |
| statistician | Run statistical analyses | GPT-4o |
| modeler | Fit predictive models | GPT-4o |
| hypothesis_generator | Generate hypotheses | Claude Sonnet |
| critic | Evaluate hypotheses | GPT-4o |
| synthesizer | Write reports | Claude Sonnet |

## Workbench Structure

All research artifacts are stored in a persistent filesystem:

```
/workbench/
├── library/          # Papers and search results
├── facts/            # Extracted facts with provenance
├── tables/           # Compiled data tables
├── analyses/         # Statistical results
├── models/           # Fitted models
├── hypotheses/       # Generated hypotheses and critiques
└── reports/          # Final research reports
```

## Requirements

- Python 3.11+
- API keys for LLM providers (Anthropic, OpenAI)
- Optional: PostgreSQL for persistent storage

## Environment Variables

```bash
ANTHROPIC_API_KEY=your-anthropic-key
OPENAI_API_KEY=your-openai-key
```

## License

MIT License - see LICENSE file for details.

## Acknowledgments

Built on:
- [LangChain Deep Agents](https://docs.langchain.com/oss/python/deepagents/)
- [LangGraph](https://langchain-ai.github.io/langgraph/)
- Inspired by [Poetiq ARC-AGI Solver](https://github.com/poetiq-ai/arc-agi-solver)
