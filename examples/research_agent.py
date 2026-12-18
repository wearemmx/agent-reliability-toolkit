"""A tiny, dependency-injected agent workflow demonstrating trace instrumentation.

The default search tool is a deterministic local stub, not a real web search.
Replace it with your own callable to integrate a real tool.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from agent_reliability import RunReport, RunTrace, evaluate_run

SearchTool = Callable[[str], list[str]]


@dataclass(frozen=True)
class AgentResult:
    answer: str
    trace: RunTrace
    report: RunReport


def run_research_agent(query: str, search_tool: SearchTool) -> AgentResult:
    """Run plan -> tool -> summarize while recording each lifecycle transition."""
    trace = RunTrace("research-agent-demo")

    trace.start_step("plan", input_data={"query": query})
    plan = {"tool": "search", "query": query}
    trace.finish_step("plan", "succeeded", output_data=plan)

    trace.start_step(
        "search",
        input_data={"query": query},
        metadata={"tool": "injected-search"},
    )
    try:
        results = search_tool(query)
    except Exception as exc:
        trace.finish_step("search", "failed", error=exc)
        report = evaluate_run(
            trace,
            required_steps=["plan", "search", "summarize"],
            require_terminal_success=False,
        )
        return AgentResult("", trace, report)
    trace.finish_step("search", "succeeded", output_data={"result_count": len(results)})

    trace.start_step("summarize", input_data={"result_count": len(results)})
    answer = "\n".join(f"- {item}" for item in results)
    trace.finish_step("summarize", "succeeded", output_data={"answer": answer})

    report = evaluate_run(
        trace,
        required_steps=["plan", "search", "summarize"],
    )
    return AgentResult(answer, trace, report)


def demo_search_tool(query: str) -> list[str]:
    """Return deterministic fixture data so the example works offline."""
    return [
        f"Local demo result A for: {query}",
        f"Local demo result B for: {query}",
    ]


if __name__ == "__main__":
    result = run_research_agent("agent observability", demo_search_tool)
    print("ANSWER")
    print(result.answer)
    print("\nRELIABILITY REPORT")
    print(result.report.to_dict())
    print("\nTRACE JSON")
    print(result.trace.to_json())
