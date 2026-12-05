"""
Project Analysis — evaluates project complexity, technology stack,
innovation, scalability, and overall project quality.
"""

import re
from typing import Optional, Dict, List


class ProjectAnalyzer:
    AI_KEYWORDS: set[str] = {
        "ai", "machine learning", "deep learning", "nlp", "computer vision",
        "neural network", "tensorflow", "pytorch", "gpt", "llm", "bert",
        "transformer", "recommendation", "prediction", "classification",
        "regression", "clustering", "natural language",
    }

    SCALABILITY_KEYWORDS: set[str] = {
        "microservices", "distributed", "scalable", "high availability",
        "load balancing", "caching", "message queue", "kafka", "rabbitmq",
        "kubernetes", "docker", "cloud", "aws", "gcp", "azure",
        "horizontal scaling", "vertical scaling", "sharding", "replication",
    }

    ARCHITECTURE_KEYWORDS: set[str] = {
        "microservices", "event-driven", "cqs", "cqrs", "hexagonal",
        "onion", "clean architecture", "domain-driven", "ddd", "mvc",
        "mvvm", "rest", "graphql", "grpc", "serverless", "lambda",
        "pipeline", "data pipeline", "etl",
    }

    DEPLOYMENT_KEYWORDS: set[str] = {
        "ci/cd", "deployment", "docker", "kubernetes", "jenkins",
        "github actions", "gitlab ci", "terraform", "ansible", "helm",
        "monitoring", "logging", "prometheus", "grafana", "production",
    }

    INNOVATION_KEYWORDS: set[str] = {
        "patent", "novel", "innovative", "first-of-its-kind", "groundbreaking",
        "state-of-the-art", "cutting-edge", "breakthrough", "sota",
    }

    def __init__(self):
        pass

    def analyze(self, projects: List[Dict]) -> Dict:
        if not projects:
            return {
                "project_count": 0,
                "overall_project_score": 0.0,
                "project_scores": [],
            }

        project_scores = []
        for project in projects:
            score = self._score_single_project(project)
            project_scores.append(score)

        avg_score = sum(ps["overall_project_score"] for ps in project_scores) / len(project_scores)

        return {
            "project_count": len(projects),
            "overall_project_score": round(avg_score, 2),
            "project_scores": project_scores,
        }

    def _score_single_project(self, project: Dict) -> Dict:
        name = project.get("name", "Unknown")
        description = (project.get("description") or "").lower()
        technologies = [t.lower() for t in (project.get("technologies") or [])]
        highlights = [h.lower() for h in (project.get("highlights") or [])]
        combined = description + " " + " ".join(highlights)

        tech_count = len(technologies)

        complexity_score = min(1.0, tech_count / 8.0)
        technology_score = min(1.0, tech_count / 5.0) * 0.5 + 0.3 * (len(set(technologies) & {"python", "javascript", "typescript", "java", "go", "rust"}) > 0)
        innovation_score = min(1.0, sum(1 for kw in self.INNOVATION_KEYWORDS if kw in combined) / 3.0)
        ai_usage_score = min(1.0, sum(1 for kw in self.AI_KEYWORDS if kw in combined) / 3.0)
        scalability_score = min(1.0, sum(1 for kw in self.SCALABILITY_KEYWORDS if kw in combined) / 3.0)
        business_value_score = self._estimate_business_value(combined, highlights)
        architecture_score = min(1.0, sum(1 for kw in self.ARCHITECTURE_KEYWORDS if kw in combined) / 3.0)
        deployment_score = min(1.0, sum(1 for kw in self.DEPLOYMENT_KEYWORDS if kw in combined) / 3.0)

        overall = (
            0.15 * complexity_score +
            0.15 * technology_score +
            0.10 * innovation_score +
            0.15 * ai_usage_score +
            0.10 * scalability_score +
            0.10 * business_value_score +
            0.10 * architecture_score +
            0.15 * deployment_score
        )

        return {
            "project_name": name,
            "complexity_score": round(complexity_score, 2),
            "technology_score": round(technology_score, 2),
            "innovation_score": round(innovation_score, 2),
            "ai_usage_score": round(ai_usage_score, 2),
            "scalability_score": round(scalability_score, 2),
            "business_value_score": round(business_value_score, 2),
            "architecture_score": round(architecture_score, 2),
            "deployment_score": round(deployment_score, 2),
            "overall_project_score": round(overall, 2),
        }

    def _estimate_business_value(self, description: str, highlights: List[str]) -> float:
        value_indicators = {
            "revenue": 0.3, "saved": 0.3, "increased": 0.3, "reduced": 0.3,
            "improved": 0.2, "automated": 0.3, "optimized": 0.2, "scaled": 0.2,
            "users": 0.2, "customers": 0.2, "clients": 0.2, "production": 0.2,
            "deployed": 0.2, "launched": 0.2, "delivered": 0.1,
        }
        combined = description + " " + " ".join(highlights)
        score = 0.3  # base
        for indicator, weight in value_indicators.items():
            if indicator in combined:
                score += weight
        return min(1.0, score)


project_analyzer = ProjectAnalyzer()
