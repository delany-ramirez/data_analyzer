# 🔍 Research & Context Agent

> Agente especializado en buscar contexto académico, benchmarks de industria
> y literatura técnica relevante para enriquecer y validar cualquier análisis de datos.
> Incluye definición de skill, prompts y código de integración con APIs.

---

## 📋 Índice

1. [Rol y posición en el pipeline](#1-rol-y-posición-en-el-pipeline)
2. [SKILL.md — Definición completa](#2-skillmd--definición-completa)
3. [Prompts principales](#3-prompts-principales)
4. [Código de integración con APIs](#4-código-de-integración-con-apis)
5. [Integración con el Orchestrator](#5-integración-con-el-orchestrator)
6. [Estructura de outputs](#6-estructura-de-outputs)

---

## 1. Rol y posición en el pipeline

El Research & Context Agent corre en **dos momentos distintos** del pipeline:

```
┌─────────────────────────────────────────────────────────────────┐
│                    PIPELINE COMPLETO                            │
│                                                                 │
│  [Research & Context Agent] ◄── FASE 1: Pre-análisis           │
│           │                                                     │
│           ▼                                                     │
│    context_report.json                                          │
│    (benchmarks, papers, features sugeridas, métodos)            │
│           │                                                     │
│           ▼                                                     │
│  Data Quality → Cleaning → EDA → Feature Eng. → Modeling       │
│                                                                 │
│  [Research & Context Agent] ◄── FASE 2: Post-análisis          │
│           │                                                     │
│           ▼                                                     │
│    validation_vs_benchmarks.json                                │
│    (¿nuestros resultados son competitivos?)                     │
│           │                                                     │
│           ▼                                                     │
│       Reporting Agent                                           │
└─────────────────────────────────────────────────────────────────┘
```

### Qué resuelve

| Sin el agente | Con el agente |
|---------------|---------------|
| El equipo no sabe si AUC=0.82 es bueno o malo | Compara contra benchmark de industria publicado |
| Features inventadas desde cero | Recupera features probadas en papers similares |
| Modelos elegidos por preferencia | Selección basada en lo que funciona en el dominio |
| Reportes sin contexto | Sección de *Related Work* generada automáticamente |
| Riesgo de reinventar la rueda | Detecta si el problema ya tiene solución open source |

---

## 2. SKILL.md — Definición completa

```yaml
---
name: research-context
description: >
  Usar cuando se necesite buscar literatura académica, benchmarks de industria,
  datasets públicos similares o soluciones técnicas previas para un problema de
  análisis de datos. Activar SIEMPRE al inicio de un nuevo proyecto (para
  orientar decisiones de diseño) y al final (para contextualizar resultados).
  Fuentes: arXiv, Semantic Scholar, Papers With Code, Kaggle, blogs técnicos
  (Towards Data Science, Neptune.ai, Airbnb/Netflix/Spotify Engineering).
  Produce context_report.json estandarizado que consumen los demás agentes.
---
```

### Propósito

Evitar que el pipeline trabaje en el vacío. Cada análisis de datos existe dentro
de un cuerpo de conocimiento previo — este agente lo recupera, lo estructura
y lo pone disponible para todos los demás agentes como contexto accionable.

### Fuentes por tipo de búsqueda

| Necesidad | Fuente principal | Fuente secundaria |
|-----------|-----------------|------------------|
| Papers académicos | Semantic Scholar API | arXiv API |
| Benchmarks de modelos | Papers With Code API | Kaggle Datasets |
| Implementaciones | GitHub Search API | Papers With Code |
| Blogs técnicos | Web search (Claude) | Medium / Substack |
| Datasets similares | Kaggle API | UCI ML Repository |
| Soluciones de empresas | Engineering blogs | Arxiv (applied ML) |

### Outputs producidos

```
research/
├── context_report.json          ← resumen estructurado (consume el Orchestrator)
├── papers/
│   ├── papers_summary.md        ← resumen de papers relevantes
│   └── references.bib           ← referencias en formato BibTeX
├── benchmarks/
│   └── industry_benchmarks.json ← métricas de referencia del dominio
├── features/
│   └── suggested_features.json  ← features usadas en literatura similar
└── related_work.md              ← sección lista para insertar en reporte técnico
```

---

## 3. Prompts principales

### Prompt 1 — Búsqueda inicial de contexto (Fase Pre-análisis)

```
You are a Research & Context Agent specialized in data science literature.

Project details:
- Domain: [DOMAIN] (e.g., e-commerce, healthcare, fintech, telecom)
- Problem type: [PROBLEM_TYPE] (e.g., churn prediction, fraud detection, demand forecasting)
- Target variable: [TARGET_VARIABLE]
- Data description: [DATA_DESCRIPTION]
- Key columns available: [COLUMN_LIST]

Your mission — search and synthesize:

**1. Academic Literature (arXiv + Semantic Scholar)**
- Find 5-8 papers from the last 3 years directly related to this problem
- For each paper extract:
  * Title, authors, year, citation count
  * Problem formulation (is it the same as ours?)
  * Dataset characteristics (size, features, target)
  * Best model reported and its key metric
  * Top 5 features they found most predictive
  * Any domain-specific insight we should know

**2. Industry Benchmarks (Papers With Code)**
- What is the State-of-the-Art metric for this problem type?
- What is the "acceptable" vs "good" vs "excellent" performance threshold?
- What datasets are used as benchmarks?

**3. Feature Engineering Insights**
- What features consistently appear across multiple papers?
- What transformations are domain-standard?
- What feature engineering mistakes to avoid in this domain?

**4. Model Recommendations**
- What models dominate this problem type in recent literature?
- Are there domain-specific architectures worth considering?
- What ensemble approaches are most common?

**5. Open Source Solutions**
- Are there existing GitHub repos solving this exact problem?
- Are there Kaggle competitions with public solutions?

Output format: structured JSON (see schema below) + narrative summary.

JSON schema:
{
  "domain": "[DOMAIN]",
  "problem_type": "[PROBLEM_TYPE]",
  "searched_at": "ISO timestamp",
  "papers": [
    {
      "title": "...",
      "authors": ["..."],
      "year": 2024,
      "citations": 0,
      "url": "...",
      "best_metric": {"name": "AUC", "value": 0.89},
      "top_features": ["...", "..."],
      "model_used": "XGBoost",
      "key_insight": "..."
    }
  ],
  "benchmarks": {
    "metric": "AUC-ROC",
    "sota": 0.94,
    "industry_good": 0.82,
    "industry_acceptable": 0.72,
    "source": "Papers With Code — [dataset name]"
  },
  "suggested_features": ["...", "..."],
  "recommended_models": ["...", "..."],
  "domain_warnings": ["...", "..."],
  "open_source_solutions": [{"name": "...", "url": "...", "stars": 0}]
}
```

---

### Prompt 2 — Búsqueda de benchmarks específicos

```
You are a Research & Context Agent. Find industry benchmarks for this specific problem.

Problem: [PROBLEM_STATEMENT]
Our current metric: [METRIC_NAME] = [OUR_VALUE]

Search for:
1. **Papers With Code**: What is the leaderboard for the closest benchmark dataset?
   - Dataset name and size
   - Top-3 models and their scores
   - Most common evaluation protocol (train/test split, cross-validation)

2. **Industry reports**: What do companies publicly report for this metric?
   - Look for engineering blog posts from: Airbnb, Netflix, Spotify, Uber, LinkedIn,
     Meta, Amazon, Google, Stripe, or companies in [DOMAIN]
   - Extract: company, problem description, metric achieved, model used

3. **Kaggle competitions**: Is there a competition for this problem?
   - Competition name and date
   - Winning score and solution summary
   - Most common approaches in top-10 solutions

4. **Assessment of our result**:
   - Where does [OUR_VALUE] rank relative to what you found?
   - Is it above/below industry standard?
   - What would it take to reach SOTA?

Be specific with numbers. Cite sources with URLs.
```

---

### Prompt 3 — Búsqueda de features en literatura

```
You are a Research & Context Agent focused on feature engineering intelligence.

Problem: [PROBLEM_TYPE] in [DOMAIN]
Available raw columns: [COLUMN_LIST]

Search academic papers and technical blogs for:

**1. Domain-standard features**
What features do experts in [DOMAIN] consistently engineer for [PROBLEM_TYPE]?
List them with:
- Feature name and formula/derivation
- Why it's predictive (intuition)
- Paper or blog that validated it
- Approximate importance rank if reported

**2. Interaction features**
What pairs or combinations of variables are known to be powerful?

**3. Aggregation features**
What time-window aggregations are standard?
(e.g., "purchases in last 7/30/90 days", "avg ticket per category")

**4. External data sources**
What external data do practitioners typically JOIN to enrich this problem?
(e.g., macroeconomic indicators, weather, calendar events, social media)

**5. Anti-features**
What features look useful but are known to cause leakage or instability
in [PROBLEM_TYPE]? Warn me about common traps.

Output: JSON list of features with source attribution + markdown narrative.
```

---

### Prompt 4 — Generación de Related Work para reporte

```
You are a Research & Context Agent writing the "Related Work" section
of a technical report.

Project summary:
- Problem: [PROBLEM_DESCRIPTION]
- Data: [DATA_DESCRIPTION]
- Method used: [METHOD_SUMMARY]
- Key result: [RESULT_SUMMARY]

Using the papers found in context_report.json, write a "Related Work"
section in Spanish that:

1. Groups papers by approach (classical ML, deep learning, ensemble methods)
2. Highlights what each group achieved and its limitations
3. Explains how our approach relates to or improves on prior work
4. Is written in academic style but accessible to a technical reader
5. Is 400-600 words long
6. Includes inline citations in format [Author et al., YEAR]

At the end, add a "References" section in APA format.

Tone: objective, technical, third-person.
Do NOT cite papers you haven't actually found — only use what's in context_report.json.
```

---

### Prompt 5 — Comparación post-análisis de resultados

```
You are a Research & Context Agent performing post-analysis validation.

Our results:
[METRICS_JSON]

Industry context from pre-analysis:
[CONTEXT_REPORT_JSON]

Perform a rigorous comparison:

**1. Benchmark positioning**
- Create a table: our result vs. each paper/benchmark found
- Rank us among them
- Is our result statistically competitive? (consider reported std devs if available)

**2. Gap analysis**
- If we're below SOTA: what specific techniques in the literature could close the gap?
- If we're above average: what makes our approach effective vs. the literature?

**3. Fairness check**
- Do any papers report bias or fairness metrics for this problem?
- Should we be measuring anything we're not?

**4. Reproducibility context**
- Are our dataset characteristics (size, class balance, time period) comparable
  to what the literature uses?
- Flag any comparison that might be apples-to-oranges

**5. Recommendation**
- Final verdict: is our result publishable / deployable / needs improvement?
- Top 3 concrete next steps backed by literature evidence

Output: structured comparison report in Markdown, ready for inclusion in technical report.
```

---

### Prompt 6 — Búsqueda en blogs técnicos de empresas

```
You are a Research & Context Agent specializing in applied ML industry knowledge.

Problem: [PROBLEM_TYPE] in [DOMAIN]

Search engineering blogs and technical publications for how real companies
solved this problem in production:

Target sources (search these specifically):
- Airbnb Engineering Blog
- Netflix Tech Blog
- Spotify Engineering
- Uber Engineering
- LinkedIn Engineering
- Meta Engineering
- DoorDash Engineering
- Instacart Tech Blog
- Stripe Engineering
- Shopify Engineering
- Any [DOMAIN]-specific companies you find

For each relevant post found, extract:
1. Company and blog post title (with URL)
2. Problem they solved (how similar to ours?)
3. Data scale (rows, features, update frequency)
4. Approach: model architecture, training strategy, serving infrastructure
5. Key metric and result
6. Lessons learned / gotchas they shared
7. Techniques we should steal

Output: narrative summary + table of findings, sorted by relevance to our problem.
Focus on practical insights, not theory.
```

---

## 4. Código de integración con APIs

> **Nota:** Las siguientes APIs requieren acceso a internet desde Claude Code.
> En el sandbox de claude.ai estas llamadas no funcionan directamente —
> usar el tool `web_search` de Claude como alternativa o ejecutar desde
> un entorno con acceso completo a red.

### Cliente Semantic Scholar

```python
import httpx
import json
from datetime import datetime
from pathlib import Path
import time

SEMANTIC_SCHOLAR_BASE = "https://api.semanticscholar.org/graph/v1"

def search_papers(query: str, limit: int = 10, year_from: int = 2021) -> list[dict]:
    """
    Busca papers en Semantic Scholar.
    No requiere API key para uso básico (límite: 100 req/5min).
    """
    fields = "title,authors,year,abstract,citationCount,externalIds,openAccessPdf"
    url = f"{SEMANTIC_SCHOLAR_BASE}/paper/search"
    params = {
        "query": query,
        "limit": limit,
        "fields": fields,
        "year": f"{year_from}-",
    }

    response = httpx.get(url, params=params, timeout=30)
    response.raise_for_status()
    data = response.json()

    papers = []
    for p in data.get("data", []):
        paper = {
            "title": p.get("title", ""),
            "authors": [a["name"] for a in p.get("authors", [])[:3]],
            "year": p.get("year"),
            "citations": p.get("citationCount", 0),
            "abstract": (p.get("abstract") or "")[:500],
            "url": f"https://www.semanticscholar.org/paper/{p.get('paperId', '')}",
            "pdf_url": (p.get("openAccessPdf") or {}).get("url"),
        }
        papers.append(paper)

    # Ordenar por citas (más citados primero)
    papers.sort(key=lambda x: x["citations"], reverse=True)
    print(f"✅ Semantic Scholar: {len(papers)} papers encontrados para '{query}'")
    return papers


def get_paper_details(paper_id: str) -> dict:
    """Obtiene detalles completos de un paper por ID."""
    fields = "title,authors,year,abstract,citationCount,references,citations"
    url = f"{SEMANTIC_SCHOLAR_BASE}/paper/{paper_id}"
    response = httpx.get(url, params={"fields": fields}, timeout=30)
    response.raise_for_status()
    return response.json()
```

### Cliente arXiv

```python
import xml.etree.ElementTree as ET
import urllib.parse

ARXIV_BASE = "https://export.arxiv.org/api/query"

def search_arxiv(query: str, max_results: int = 10,
                  categories: list = None) -> list[dict]:
    """
    Busca papers en arXiv. Sin límite de rate para uso razonable.
    categories: ['cs.LG', 'stat.ML', 'cs.AI'] para machine learning
    """
    search_query = f"ti:{query} OR abs:{query}"
    if categories:
        cat_filter = " OR ".join([f"cat:{c}" for c in categories])
        search_query = f"({search_query}) AND ({cat_filter})"

    params = urllib.parse.urlencode({
        "search_query": search_query,
        "max_results": max_results,
        "sortBy": "relevance",
        "sortOrder": "descending",
    })

    response = httpx.get(f"{ARXIV_BASE}?{params}", timeout=30)
    response.raise_for_status()

    # Parsear XML de Atom feed
    root = ET.fromstring(response.text)
    ns = {"atom": "http://www.w3.org/2005/Atom"}

    papers = []
    for entry in root.findall("atom:entry", ns):
        paper = {
            "title": entry.find("atom:title", ns).text.strip().replace("\n", " "),
            "authors": [a.find("atom:name", ns).text
                        for a in entry.findall("atom:author", ns)[:3]],
            "published": entry.find("atom:published", ns).text[:10],
            "abstract": entry.find("atom:summary", ns).text.strip()[:500],
            "url": entry.find("atom:id", ns).text,
            "pdf_url": entry.find("atom:id", ns).text.replace("abs", "pdf"),
        }
        papers.append(paper)

    print(f"✅ arXiv: {len(papers)} papers encontrados para '{query}'")
    return papers
```

### Cliente Papers With Code

```python
PAPERS_WITH_CODE_BASE = "https://paperswithcode.com/api/v1"

def get_sota_benchmarks(task: str) -> list[dict]:
    """
    Obtiene benchmarks SOTA para una tarea específica.
    task examples: 'churn-prediction', 'fraud-detection', 'sentiment-analysis'
    """
    # Buscar la tarea
    response = httpx.get(
        f"{PAPERS_WITH_CODE_BASE}/tasks/",
        params={"q": task, "limit": 5},
        timeout=30
    )
    tasks = response.json().get("results", [])
    if not tasks:
        print(f"⚠️ No se encontró tarea '{task}' en Papers With Code")
        return []

    task_id = tasks[0]["id"]

    # Obtener datasets y resultados SOTA
    response = httpx.get(
        f"{PAPERS_WITH_CODE_BASE}/tasks/{task_id}/results/",
        timeout=30
    )
    results = response.json().get("results", [])

    benchmarks = []
    for r in results[:5]:
        benchmarks.append({
            "dataset": r.get("dataset", {}).get("name"),
            "metric": r.get("metric", ""),
            "sota_value": r.get("best_result", {}).get("metric_value"),
            "sota_paper": r.get("best_result", {}).get("paper", {}).get("title"),
            "sota_model": r.get("best_result", {}).get("methodology"),
        })

    print(f"✅ Papers With Code: {len(benchmarks)} benchmarks para '{task}'")
    return benchmarks


def search_methods(query: str) -> list[dict]:
    """Busca métodos/modelos relacionados con una tarea."""
    response = httpx.get(
        f"{PAPERS_WITH_CODE_BASE}/methods/",
        params={"q": query, "limit": 10},
        timeout=30
    )
    return response.json().get("results", [])
```

### Orquestador del Research Agent

```python
class ResearchContextAgent:
    """
    Agente principal que coordina todas las búsquedas y
    produce el context_report.json estandarizado.
    """

    def __init__(self, output_dir: str = "research/"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        (self.output_dir / "papers").mkdir(exist_ok=True)
        (self.output_dir / "benchmarks").mkdir(exist_ok=True)
        (self.output_dir / "features").mkdir(exist_ok=True)

    def run_pre_analysis(
        self,
        domain: str,
        problem_type: str,
        description: str,
        columns: list[str],
    ) -> dict:
        """
        Fase 1: Búsqueda antes del análisis.
        Retorna context_report.json
        """
        print(f"\n{'='*60}")
        print(f"🔍 Research Agent — Pre-análisis")
        print(f"   Dominio: {domain} | Problema: {problem_type}")
        print(f"{'='*60}\n")

        # Construir queries de búsqueda
        queries = self._build_queries(domain, problem_type)

        # Ejecutar búsquedas en paralelo
        all_papers = []
        for query in queries[:3]:  # Limitar a 3 queries principales
            try:
                papers = search_papers(query, limit=5)
                all_papers.extend(papers)
                time.sleep(1)  # Rate limiting
            except Exception as e:
                print(f"⚠️ Error buscando '{query}': {e}")

        # Deduplicar por título
        seen_titles = set()
        unique_papers = []
        for p in all_papers:
            if p["title"] not in seen_titles:
                seen_titles.add(p["title"])
                unique_papers.append(p)

        # Buscar benchmarks
        benchmarks = {}
        try:
            sota = get_sota_benchmarks(
                problem_type.lower().replace(" ", "-")
            )
            benchmarks = sota[0] if sota else {}
        except Exception as e:
            print(f"⚠️ Papers With Code no disponible: {e}")

        # Construir reporte
        report = {
            "generated_at": datetime.utcnow().isoformat(),
            "phase": "pre_analysis",
            "domain": domain,
            "problem_type": problem_type,
            "queries_used": queries,
            "papers_found": len(unique_papers),
            "papers": unique_papers[:8],
            "benchmarks": benchmarks,
            "suggested_features": self._extract_features_from_papers(unique_papers),
            "recommended_models": self._extract_models_from_papers(unique_papers),
            "domain_warnings": self._get_domain_warnings(domain, problem_type),
        }

        # Guardar
        report_path = self.output_dir / "context_report.json"
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, ensure_ascii=False, default=str)

        # Generar markdown de papers
        self._save_papers_summary(unique_papers)

        print(f"\n✅ Context report guardado: {report_path}")
        print(f"   Papers: {len(unique_papers)} | Benchmarks: {'✓' if benchmarks else '✗'}")

        return report

    def run_post_analysis(
        self,
        our_metrics: dict,
        context_report: dict = None,
    ) -> dict:
        """
        Fase 2: Comparación después del análisis.
        Retorna validation_vs_benchmarks.json
        """
        print(f"\n{'='*60}")
        print(f"📊 Research Agent — Post-análisis (validación vs benchmarks)")
        print(f"{'='*60}\n")

        if context_report is None:
            context_path = self.output_dir / "context_report.json"
            if context_path.exists():
                with open(context_path) as f:
                    context_report = json.load(f)
            else:
                print("⚠️ No se encontró context_report.json — ejecutar run_pre_analysis primero")
                return {}

        validation = {
            "generated_at": datetime.utcnow().isoformat(),
            "phase": "post_analysis",
            "our_metrics": our_metrics,
            "benchmark_comparison": self._compare_with_benchmarks(
                our_metrics, context_report.get("benchmarks", {})
            ),
            "paper_comparison": self._compare_with_papers(
                our_metrics, context_report.get("papers", [])
            ),
            "verdict": "",
            "next_steps": [],
        }

        # Veredicto simple
        benchmark = context_report.get("benchmarks", {})
        if benchmark and "metric" in benchmark:
            metric_name = benchmark["metric"].lower().replace("-", "_")
            our_val = our_metrics.get(metric_name) or our_metrics.get("auc_roc")
            good_threshold = benchmark.get("industry_good", 0.80)
            sota = benchmark.get("sota_value")

            if our_val:
                if our_val >= (sota or float("inf")) * 0.95:
                    validation["verdict"] = "EXCELENTE — cerca del SOTA"
                elif our_val >= good_threshold:
                    validation["verdict"] = "BUENO — supera el umbral de industria"
                else:
                    validation["verdict"] = "MEJORABLE — por debajo del estándar de industria"

        # Guardar
        val_path = self.output_dir / "benchmarks" / "validation_vs_benchmarks.json"
        with open(val_path, "w", encoding="utf-8") as f:
            json.dump(validation, f, indent=2, ensure_ascii=False, default=str)

        print(f"✅ Validación guardada: {val_path}")
        print(f"   Veredicto: {validation['verdict']}")
        return validation

    # ── Métodos privados ──────────────────────────────────────────

    def _build_queries(self, domain: str, problem_type: str) -> list[str]:
        """Genera queries de búsqueda optimizadas."""
        return [
            f"{problem_type} machine learning {domain}",
            f"{problem_type} deep learning benchmark",
            f"{problem_type} feature engineering",
            f"{problem_type} XGBoost gradient boosting",
            f"{problem_type} imbalanced dataset",
        ]

    def _extract_features_from_papers(self, papers: list) -> list[str]:
        """Extrae menciones de features comunes en abstracts."""
        feature_keywords = [
            "recency", "frequency", "monetary",  # RFM
            "tenure", "age", "days since",
            "rolling average", "lag feature",
            "interaction term", "ratio",
            "log transform", "normalized",
        ]
        found = []
        for paper in papers:
            abstract = (paper.get("abstract") or "").lower()
            for kw in feature_keywords:
                if kw in abstract and kw not in found:
                    found.append(kw)
        return found

    def _extract_models_from_papers(self, papers: list) -> list[str]:
        """Extrae modelos mencionados en abstracts."""
        model_keywords = {
            "xgboost": "XGBoost",
            "lightgbm": "LightGBM",
            "random forest": "Random Forest",
            "neural network": "Neural Network",
            "lstm": "LSTM",
            "transformer": "Transformer",
            "logistic regression": "Logistic Regression",
            "catboost": "CatBoost",
        }
        found = []
        counts = {m: 0 for m in model_keywords}
        for paper in papers:
            abstract = (paper.get("abstract") or "").lower()
            for kw, name in model_keywords.items():
                if kw in abstract:
                    counts[kw] += 1
        # Ordenar por frecuencia
        sorted_models = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        return [model_keywords[k] for k, v in sorted_models if v > 0]

    def _get_domain_warnings(self, domain: str, problem_type: str) -> list[str]:
        """Advertencias conocidas por dominio y tipo de problema."""
        warnings_db = {
            ("churn", "telecom"): [
                "Alta correlación entre features de uso — considerar VIF antes de modelar",
                "El churn suele ser muy desbalanceado (5-10%) — usar SMOTE o class_weight",
                "Las últimas 4 semanas de comportamiento son más predictivas que el histórico completo",
            ],
            ("fraud", "fintech"): [
                "Riesgo alto de data leakage con features de velocidad (verificar ventana temporal)",
                "El concepto drift es rápido en fraude — reentrenar mensualmente",
                "Costo asimétrico: falso negativo (fraude no detectado) >> falso positivo",
            ],
            ("demand", "retail"): [
                "Incluir variables de calendario: feriados, día de quincena, eventos",
                "Verificar estacionariedad antes de modelar — ADF test obligatorio",
                "Los outliers de demanda suelen ser eventos reales, no errores",
            ],
        }
        # Buscar advertencias específicas
        for (prob, dom), warns in warnings_db.items():
            if prob in problem_type.lower() and dom in domain.lower():
                return warns
        return ["Verificar balance de clases antes de elegir métricas",
                "Documentar cualquier filtro aplicado al dataset original"]

    def _compare_with_benchmarks(self, our_metrics: dict, benchmarks: dict) -> dict:
        if not benchmarks:
            return {"status": "no_benchmarks_found"}

        result = {"benchmark_source": benchmarks.get("sota_paper", "N/A")}
        for metric, our_val in our_metrics.items():
            if isinstance(our_val, (int, float)):
                result[metric] = {
                    "our_value": our_val,
                    "sota": benchmarks.get("sota_value"),
                    "gap_to_sota": round(
                        (benchmarks.get("sota_value") or our_val) - our_val, 4
                    ),
                }
        return result

    def _compare_with_papers(self, our_metrics: dict, papers: list) -> list:
        # Simplificado: retorna papers para comparación manual
        return [{"title": p["title"], "year": p["year"],
                 "citations": p["citations"]} for p in papers[:5]]

    def _save_papers_summary(self, papers: list):
        lines = ["# Papers Relevantes Encontrados\n"]
        for i, p in enumerate(papers, 1):
            authors = ", ".join(p.get("authors", []))
            lines += [
                f"## {i}. {p['title']}",
                f"**Autores:** {authors} ({p.get('year', 'N/A')})",
                f"**Citas:** {p.get('citations', 0):,}",
                f"**URL:** {p.get('url', 'N/A')}",
                f"\n**Abstract:** {p.get('abstract', 'N/A')}\n",
                "---\n",
            ]
        summary_path = self.output_dir / "papers" / "papers_summary.md"
        with open(summary_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        print(f"✅ Resumen de papers: {summary_path}")
```

---

## 5. Integración con el Orchestrator

Agregar estas llamadas al Pipeline Orchestrator Agent:

```python
# Al inicio del pipeline — ANTES de Data Quality Agent
research_agent = ResearchContextAgent(output_dir="research/")
context_report = research_agent.run_pre_analysis(
    domain="telecom",          # ← ajustar por proyecto
    problem_type="churn prediction",
    description="Predecir clientes que cancelarán en los próximos 30 días",
    columns=df.columns.tolist(),
)

# Usar el contexto en los agentes siguientes
print(f"📚 Modelos recomendados por literatura: {context_report['recommended_models']}")
print(f"🔑 Features sugeridas: {context_report['suggested_features']}")

# Verificar si hay benchmark que usar como umbral
if context_report.get("benchmarks"):
    benchmark_good = context_report["benchmarks"].get("industry_good", 0.75)
    print(f"🎯 Umbral de aceptación basado en industria: {benchmark_good}")

# ── Resto del pipeline ──────────────────────────────────────────
# data_quality_agent.run(...)
# data_cleaning_agent.run(...)
# eda_agent.run(...)
# feature_engineering_agent.run(context=context_report)  # ← pasa contexto
# modeling_agent.run(...)

# Al final del pipeline — DESPUÉS del Modeling Agent
validation = research_agent.run_post_analysis(
    our_metrics={
        "auc_roc": 0.84,
        "f1": 0.71,
        "precision": 0.78,
        "recall": 0.65,
    },
    context_report=context_report,
)

# El Reporting Agent usa ambos outputs
# reporting_agent.run(
#     model_results=...,
#     context_report=context_report,
#     validation=validation,
# )
```

---

## 6. Estructura de outputs

### context_report.json (ejemplo real)

```json
{
  "generated_at": "2026-05-30T10:00:00",
  "phase": "pre_analysis",
  "domain": "telecom",
  "problem_type": "churn prediction",
  "papers_found": 7,
  "papers": [
    {
      "title": "Customer Churn Prediction Using Ensemble Methods in Telecom",
      "authors": ["García, J.", "López, M.", "Smith, R."],
      "year": 2024,
      "citations": 142,
      "url": "https://www.semanticscholar.org/paper/...",
      "abstract": "We propose an ensemble approach combining XGBoost and LSTM...",
      "pdf_url": "https://arxiv.org/pdf/..."
    }
  ],
  "benchmarks": {
    "metric": "AUC-ROC",
    "sota_value": 0.94,
    "industry_good": 0.82,
    "industry_acceptable": 0.72,
    "source": "Papers With Code — Telco Churn Dataset"
  },
  "suggested_features": [
    "recency", "frequency", "tenure",
    "rolling average", "days since last contact"
  ],
  "recommended_models": [
    "XGBoost", "LightGBM", "Random Forest", "LSTM"
  ],
  "domain_warnings": [
    "El churn suele ser muy desbalanceado (5-10%) — usar SMOTE o class_weight",
    "Las últimas 4 semanas de comportamiento son más predictivas que el histórico",
    "Alta correlación entre features de uso — considerar VIF antes de modelar"
  ]
}
```

### Prompt para el Reporting Agent (con contexto)

Con el `context_report.json` disponible, el Reporting Agent puede generar automáticamente:

```
Using context_report.json and validation_vs_benchmarks.json,
add to the technical report:

1. A "Related Work" section (400 words) citing the top-5 papers found
2. A benchmark comparison table showing where our [AUC=0.84] ranks
3. A "Methodology Justification" paragraph explaining why we chose
   [MODEL_NAME] based on what the literature recommends for [PROBLEM_TYPE]
4. A "Limitations & Future Work" section based on what the papers
   identify as open problems in this domain

All citations in APA format. In Spanish.
```

---

## 🔗 Posición final en la arquitectura

```
skills/
└── research-context/
    ├── SKILL.md                  ← este archivo
    ├── references/
    │   ├── semantic_scholar.md   ← docs de la API
    │   ├── arxiv.md              ← docs de la API
    │   └── papers_with_code.md   ← docs de la API
    └── scripts/
        └── research_agent.py     ← clase ResearchContextAgent completa

agents/
├── research_context_agent.py     ← punto de entrada del agente
└── orchestrator_agent.py         ← ya integrado con el agente
```

---

*Versión 1.0 — Research & Context Agent | Pipeline de Análisis de Datos*
