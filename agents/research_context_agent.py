import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from skills.research_context.scripts.research_agent import ResearchContextAgent as _ResearchContextAgent
from .base_agent import BaseAgent


class ResearchContextAgent(BaseAgent):
    """
    Wraps ResearchContextAgent from the skills layer as a pipeline agent.
    Runs pre-analysis literature search and post-analysis benchmark validation.
    """

    def run(
        self,
        domain: str,
        problem_type: str,
        description: str,
        columns: list[str],
        output_dir: str = "research/",
    ) -> dict:
        self._start()
        try:
            agent = _ResearchContextAgent(output_dir=output_dir)
            result = agent.run_pre_analysis(
                domain=domain,
                problem_type=problem_type,
                description=description,
                columns=columns,
            )
            self._finish()
            return result
        except Exception as e:
            return self._fail(e)

    def run_post_analysis(
        self,
        our_metrics: dict,
        context_report: dict | None = None,
        output_dir: str = "research/",
    ) -> dict:
        self._start()
        try:
            agent = _ResearchContextAgent(output_dir=output_dir)
            result = agent.run_post_analysis(
                our_metrics=our_metrics,
                context_report=context_report,
            )
            self._finish()
            return result
        except Exception as e:
            return self._fail(e)
