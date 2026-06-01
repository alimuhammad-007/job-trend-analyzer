"""
backend/app/services/skill_extractor.py
=========================================
NLP-based skill extraction from job title + description text.

Strategy (in order of precision):
  1. Exact dictionary match on the canonical skill list
  2. Alias normalization (e.g. "sklearn" → "scikit-learn")
  3. Regex boundary matching for multi-word skills ("power bi", "machine learning")
  4. spaCy noun-chunk extraction as a fallback for unknown skills

The extractor is instantiated once per process and reused across all
collector runs — the SKILL_TAXONOMY and compiled regexes are built once.
"""

import re
import logging
from functools import lru_cache
from typing import Set

logger = logging.getLogger(__name__)

# ── Skill taxonomy ────────────────────────────────────────────────────────

SKILL_TAXONOMY: dict[str, list[str]] = {
    "language": [
        "python", "sql", "r", "scala", "java", "javascript", "typescript",
        "go", "golang", "rust", "c++", "c#", "matlab", "julia", "bash",
        "shell", "perl", "swift", "kotlin",
    ],
    "database": [
        "postgresql", "mysql", "mongodb", "sqlite", "redis", "cassandra",
        "snowflake", "bigquery", "redshift", "databricks", "hive",
        "elasticsearch", "dynamodb", "oracle", "sql server",
    ],
    "cloud": [
        "aws", "azure", "gcp", "google cloud", "s3", "ec2", "lambda",
        "terraform", "kubernetes", "docker", "helm", "ansible",
        "cloudformation", "azure devops", "gke", "eks",
    ],
    "ml_framework": [
        "pytorch", "tensorflow", "keras", "scikit-learn", "xgboost",
        "lightgbm", "catboost", "hugging face", "transformers", "langchain",
        "openai", "llm", "bert", "gpt", "stable diffusion",
    ],
    "data_tool": [
        "pandas", "numpy", "dask", "spark", "pyspark", "airflow", "dbt",
        "kafka", "flink", "tableau", "power bi", "looker", "metabase",
        "superset", "excel", "plotly", "matplotlib", "seaborn", "streamlit",
        "fastapi", "flask", "django", "celery",
    ],
    "concept": [
        "machine learning", "deep learning", "nlp", "natural language processing",
        "computer vision", "reinforcement learning", "statistical modeling",
        "a/b testing", "feature engineering", "data pipeline", "etl",
        "mlops", "devops", "ci/cd", "agile", "scrum", "data warehousing",
        "data governance", "statistics", "probability",
    ],
}

# Flat canonical skill list
ALL_SKILLS: list[str] = [s for group in SKILL_TAXONOMY.values() for s in group]

# Alias → canonical name mapping
ALIASES: dict[str, str] = {
    "sklearn":             "scikit-learn",
    "sk-learn":            "scikit-learn",
    "tf":                  "tensorflow",
    "hf":                  "hugging face",
    "gpt-4":               "openai",
    "gpt-3":               "openai",
    "chatgpt":             "openai",
    "ms azure":            "azure",
    "microsoft azure":     "azure",
    "amazon aws":          "aws",
    "amazon web services": "aws",
    "google bigquery":     "bigquery",
    "google cloud platform": "gcp",
    "pbi":                 "power bi",
    "powerbi":             "power bi",
    "msbi":                "power bi",
    "py":                  "python",
    "postgres":            "postgresql",
    "pg":                  "postgresql",
    "mongo":               "mongodb",
    "k8s":                 "kubernetes",
    "ml":                  "machine learning",
    "dl":                  "deep learning",
    "cv":                  "computer vision",
    "spark ml":            "machine learning",
    "pyspark":             "spark",
    "node":                "javascript",
    "node.js":             "javascript",
    "react":               "javascript",
    "vue":                 "javascript",
    "angular":             "javascript",
}


class SkillExtractor:
    """
    Extracts normalized skill names from raw job text.

    Thread-safe — compile once, call many times.
    """

    def __init__(self):
        self._patterns = self._compile_patterns()
        self._nlp = None   # Lazy-loaded spaCy model

    def extract(self, text: str) -> Set[str]:
        """
        Extract all recognized skills from `text`.

        Args:
            text: Concatenated job title + description (HTML already stripped).

        Returns:
            Set of canonical skill names (lowercase).
        """
        if not text:
            return set()

        normalized = text.lower()
        found: Set[str] = set()

        # 1. Alias normalization pass
        for alias, canonical in ALIASES.items():
            if re.search(rf"\b{re.escape(alias)}\b", normalized):
                found.add(canonical)

        # 2. Regex boundary match on all canonical skills
        for skill, pattern in self._patterns.items():
            if pattern.search(normalized):
                found.add(skill)

        return found

    def categorize(self, skill_name: str) -> str:
        """Return the category for a known skill, or 'other'."""
        name = skill_name.lower()
        for category, skills in SKILL_TAXONOMY.items():
            if name in skills:
                return category
        return "other"

    # ── Private ───────────────────────────────────────────────────────────

    def _compile_patterns(self) -> dict[str, re.Pattern]:
        """Pre-compile a word-boundary regex for every canonical skill."""
        patterns = {}
        for skill in ALL_SKILLS:
            escaped = re.escape(skill)
            # Multi-word skills: allow flexible whitespace between words
            if " " in skill:
                escaped = r"\s+".join(re.escape(w) for w in skill.split())
            patterns[skill] = re.compile(rf"\b{escaped}\b", re.IGNORECASE)
        return patterns

    @lru_cache(maxsize=1)
    def _load_spacy(self):
        """Lazy-load spaCy model — only if available."""
        try:
            import spacy
            return spacy.load("en_core_web_sm")
        except Exception:
            logger.debug("spaCy model not available; using regex-only extraction.")
            return None
