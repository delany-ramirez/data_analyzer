import json
import time
from datetime import datetime
from pathlib import Path

import httpx

SEMANTIC_SCHOLAR_BASE = "https://api.semanticscholar.org/graph/v1"
ARXIV_BASE = "https://export.arxiv.org/api/query"
PAPERS_WITH_CODE_BASE = "https://paperswithcode.com/api/v1"


def search_papers(query: str, limit: int = 10, year_from: int = 2021) -> list[dict]:
    fields = "title,authors,year,abstract,citationCount,externalIds,openAccessPdf"
    try:
        response = httpx.get(
            f"{SEMANTIC_SCHOLAR_BASE}/paper/search",
            params={"query": query, "limit": limit, "fields": fields, "year": f"{year_from}-"},
            timeout=30,
        )
        response.raise_for_status()
        papers = []
        for p in response.json().get("data", []):
            papers.append(
                {
                    "title": p.get("title", ""),
                    "authors": [a["name"] for a in p.get("authors", [])[:3]],
                    "year": p.get("year"),
                    "citations": p.get("citationCount", 0),
                    "abstract": (p.get("abstract") or "")[:500],
                    "url": f"https://www.semanticscholar.org/paper/{p.get('paperId', '')}",
                    "pdf_url": (p.get("openAccessPdf") or {}).get("url"),
                }
            )
        papers.sort(key=lambda x: x["citations"], reverse=True)
        print(f"✅ Semantic Scholar: {len(papers)} papers for '{query}'")
        return papers
    except Exception as e:
        print(f"⚠️  Semantic Scholar error: {e}")
        return []


def search_arxiv(
    query: str, max_results: int = 10, categories: list | None = None
) -> list[dict]:
    import urllib.parse
    import xml.etree.ElementTree as ET

    search_q = f"ti:{query} OR abs:{query}"
    if categories:
        search_q = f"({search_q}) AND ({' OR '.join(f'cat:{c}' for c in categories)})"

    params = urllib.parse.urlencode(
        {"search_query": search_q, "max_results": max_results,
         "sortBy": "relevance", "sortOrder": "descending"}
    )
    try:
        response = httpx.get(f"{ARXIV_BASE}?{params}", timeout=30)
        response.raise_for_status()
        root = ET.fromstring(response.text)
        ns = {"atom": "http://www.w3.org/2005/Atom"}
        papers = []
        for entry in root.findall("atom:entry", ns):
            papers.append(
                {
                    "title": entry.find("atom:title", ns).text.strip().replace("\n", " "),
                    "authors": [
                        a.find("atom:name", ns).text
                        for a in entry.findall("atom:author", ns)[:3]
                    ],
                    "published": entry.find("atom:published", ns).text[:10],
                    "abstract": entry.find("atom:summary", ns).text.strip()[:500],
                    "url": entry.find("atom:id", ns).text,
                }
            )
        print(f"✅ arXiv: {len(papers)} papers for '{query}'")
        return papers
    except Exception as e:
        print(f"⚠️  arXiv error: {e}")
        return []


def get_sota_benchmarks(task: str) -> list[dict]:
    try:
        r = httpx.get(
            f"{PAPERS_WITH_CODE_BASE}/tasks/",
            params={"q": task, "limit": 5},
            timeout=30,
        )
        tasks = r.json().get("results", [])
        if not tasks:
            return []
        task_id = tasks[0]["id"]
        r2 = httpx.get(f"{PAPERS_WITH_CODE_BASE}/tasks/{task_id}/results/", timeout=30)
        benchmarks = []
        for res in r2.json().get("results", [])[:5]:
            benchmarks.append(
                {
                    "dataset": res.get("dataset", {}).get("name"),
                    "metric": res.get("metric", ""),
                    "sota_value": res.get("best_result", {}).get("metric_value"),
                    "sota_paper": res.get("best_result", {}).get("paper", {}).get("title"),
                    "sota_model": res.get("best_result", {}).get("methodology"),
                }
            )
        print(f"✅ Papers With Code: {len(benchmarks)} benchmarks for '{task}'")
        return benchmarks
    except Exception as e:
        print(f"⚠️  Papers With Code error: {e}")
        return []


class ResearchContextAgent:
    """Coordinates literature search and benchmark retrieval."""

    _DOMAIN_WARNINGS = {
        ("churn", "telecom"): [
            "High correlation between usage features — consider VIF before modeling",
            "Churn is usually imbalanced (5-10%) — use SMOTE or class_weight",
            "Last 4 weeks of behaviour are more predictive than full history",
        ],
        ("fraud", "fintech"): [
            "High data leakage risk with velocity features — check temporal window",
            "Concept drift is fast in fraud — retrain monthly",
            "Asymmetric cost: false negative >> false positive",
        ],
        ("demand", "retail"): [
            "Include calendar variables: holidays, paydays, events",
            "Check stationarity before modeling — ADF test required",
            "Demand outliers are usually real events, not errors",
        ],
    }

    def __init__(self, output_dir: str = "research/"):
        self.output_dir = Path(output_dir)
        for sub in ("papers", "benchmarks", "features"):
            (self.output_dir / sub).mkdir(parents=True, exist_ok=True)

    def run_pre_analysis(
        self,
        domain: str,
        problem_type: str,
        description: str,
        columns: list[str],
    ) -> dict:
        print(f"\n{'='*60}")
        print(f"🔍 Research Agent — Pre-analysis")
        print(f"   Domain: {domain} | Problem: {problem_type}")
        print(f"{'='*60}\n")

        queries = [
            f"{problem_type} machine learning {domain}",
            f"{problem_type} deep learning benchmark",
            f"{problem_type} feature engineering",
        ]

        all_papers: list = []
        for q in queries:
            all_papers.extend(search_papers(q, limit=5))
            time.sleep(1)

        seen: set = set()
        unique_papers = [p for p in all_papers if not (p["title"] in seen or seen.add(p["title"]))]

        benchmarks: dict = {}
        sota = get_sota_benchmarks(problem_type.lower().replace(" ", "-"))
        if sota:
            benchmarks = sota[0]

        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "phase": "pre_analysis",
            "domain": domain,
            "problem_type": problem_type,
            "queries_used": queries,
            "papers_found": len(unique_papers),
            "papers": unique_papers[:8],
            "benchmarks": benchmarks,
            "suggested_features": self._extract_features(unique_papers),
            "recommended_models": self._extract_models(unique_papers),
            "domain_warnings": self._get_warnings(domain, problem_type),
        }

        report_path = self.output_dir / "context_report.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)

        self._save_papers_md(unique_papers)

        print(f"\n✅ Context report: {report_path}")
        print(f"   Papers: {len(unique_papers)} | Benchmarks: {'✓' if benchmarks else '✗'}")
        return report

    def run_post_analysis(
        self,
        our_metrics: dict,
        context_report: dict | None = None,
    ) -> dict:
        print(f"\n{'='*60}")
        print("📊 Research Agent — Post-analysis validation")
        print(f"{'='*60}\n")

        if context_report is None:
            p = self.output_dir / "context_report.json"
            if p.exists():
                with open(p) as f:
                    context_report = json.load(f)
            else:
                print("⚠️  No context_report.json found — run run_pre_analysis first")
                return {}

        benchmark = context_report.get("benchmarks", {})
        verdict = ""
        if benchmark:
            sota = benchmark.get("sota_value")
            good = benchmark.get("industry_good", 0.80)
            metric_key = next(
                (k for k in ["auc_roc", "auc", "r2"] if k in our_metrics), None
            )
            our_val = our_metrics.get(metric_key) if metric_key else None
            if our_val is not None and sota is not None:
                if our_val >= sota * 0.95:
                    verdict = "EXCELLENT — near SOTA"
                elif our_val >= good:
                    verdict = "GOOD — above industry standard"
                else:
                    verdict = "NEEDS IMPROVEMENT — below industry standard"

        validation = {
            "generated_at": datetime.utcnow().isoformat(),
            "phase": "post_analysis",
            "our_metrics": our_metrics,
            "benchmark_comparison": self._compare_benchmarks(our_metrics, benchmark),
            "paper_comparison": [
                {"title": p["title"], "year": p["year"], "citations": p["citations"]}
                for p in context_report.get("papers", [])[:5]
            ],
            "verdict": verdict,
        }

        val_path = self.output_dir / "benchmarks" / "validation_vs_benchmarks.json"
        with open(val_path, "w", encoding="utf-8") as f:
            json.dump(validation, f, indent=2, ensure_ascii=False, default=str)

        print(f"✅ Validation saved: {val_path}")
        print(f"   Verdict: {verdict or 'N/A'}")
        return validation

    # ── private ──────────────────────────────────────────────────────

    def _extract_features(self, papers: list) -> list[str]:
        kws = ["recency", "frequency", "monetary", "tenure", "age", "days since",
               "rolling average", "lag feature", "interaction term", "ratio",
               "log transform", "normalized"]
        found: list = []
        for p in papers:
            for kw in kws:
                if kw in (p.get("abstract") or "").lower() and kw not in found:
                    found.append(kw)
        return found

    def _extract_models(self, papers: list) -> list[str]:
        model_kws = {
            "xgboost": "XGBoost", "lightgbm": "LightGBM",
            "random forest": "Random Forest", "neural network": "Neural Network",
            "lstm": "LSTM", "transformer": "Transformer",
            "logistic regression": "Logistic Regression", "catboost": "CatBoost",
        }
        counts = {k: 0 for k in model_kws}
        for p in papers:
            text = (p.get("abstract") or "").lower()
            for kw in model_kws:
                if kw in text:
                    counts[kw] += 1
        return [model_kws[k] for k, v in sorted(counts.items(), key=lambda x: -x[1]) if v > 0]

    def _get_warnings(self, domain: str, problem_type: str) -> list[str]:
        for (prob, dom), warns in self._DOMAIN_WARNINGS.items():
            if prob in problem_type.lower() and dom in domain.lower():
                return warns
        return [
            "Check class balance before selecting metrics",
            "Document any filters applied to the original dataset",
        ]

    def _compare_benchmarks(self, our_metrics: dict, benchmarks: dict) -> dict:
        if not benchmarks:
            return {"status": "no_benchmarks_found"}
        result: dict = {"benchmark_source": benchmarks.get("sota_paper", "N/A")}
        for metric, val in our_metrics.items():
            if isinstance(val, (int, float)):
                result[metric] = {
                    "our_value": val,
                    "sota": benchmarks.get("sota_value"),
                    "gap_to_sota": round((benchmarks.get("sota_value") or val) - val, 4),
                }
        return result

    def _save_papers_md(self, papers: list) -> None:
        lines = ["# Relevant Papers Found\n"]
        for i, p in enumerate(papers, 1):
            authors = ", ".join(p.get("authors", []))
            lines += [
                f"## {i}. {p['title']}",
                f"**Authors:** {authors} ({p.get('year', 'N/A')})",
                f"**Citations:** {p.get('citations', 0):,}",
                f"**URL:** {p.get('url', 'N/A')}",
                f"\n**Abstract:** {p.get('abstract', 'N/A')}\n",
                "---\n",
            ]
        path = self.output_dir / "papers" / "papers_summary.md"
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"✅ Papers summary: {path}")
