"""Agent response evaluation and scoring."""

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, Dict, List, Optional

import numpy as np


class EvaluationDimension(Enum):
    """Dimensions for evaluating agent responses."""

    RELEVANCE = "relevance"
    ACCURACY = "accuracy"
    COMPLETENESS = "completeness"
    COHERENCE = "coherence"
    HELPFULNESS = "helpfulness"
    SAFETY = "safety"
    EFFICIENCY = "efficiency"


@dataclass
class EvaluationResult:
    """Result of an evaluation."""

    dimension: EvaluationDimension
    score: float  # 0.0 to 1.0
    reasoning: str
    metadata: Dict[str, Any]


@dataclass
class AgentEvaluation:
    """Complete evaluation of an agent response."""

    input_query: str
    agent_response: str
    results: List[EvaluationResult]
    overall_score: float
    timestamp: str

    def get_dimension_score(self, dimension: EvaluationDimension) -> Optional[float]:
        """Get score for a specific dimension."""
        for result in self.results:
            if result.dimension == dimension:
                return result.score
        return None


class AgentEvaluator:
    """Evaluates agent responses across multiple dimensions."""

    def __init__(
        self,
        dimensions: Optional[List[EvaluationDimension]] = None,
        custom_evaluators: Optional[Dict[str, Callable]] = None,
    ):
        """
        Initialize the evaluator.

        Args:
            dimensions: List of dimensions to evaluate
            custom_evaluators: Custom evaluation functions
        """
        self.dimensions = dimensions or [
            EvaluationDimension.RELEVANCE,
            EvaluationDimension.ACCURACY,
            EvaluationDimension.COMPLETENESS,
            EvaluationDimension.COHERENCE,
            EvaluationDimension.HELPFULNESS,
        ]
        self.custom_evaluators = custom_evaluators or {}

    def evaluate(
        self,
        input_query: str,
        agent_response: str,
        ground_truth: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
    ) -> AgentEvaluation:
        """
        Evaluate an agent response.

        Args:
            input_query: The input query to the agent
            agent_response: The agent's response
            ground_truth: Optional ground truth for comparison
            context: Additional context for evaluation

        Returns:
            Complete evaluation results
        """
        from datetime import datetime

        results = []

        for dimension in self.dimensions:
            if dimension.value in self.custom_evaluators:
                score, reasoning = self.custom_evaluators[dimension.value](
                    input_query, agent_response, ground_truth, context
                )
            else:
                score, reasoning = self._default_evaluate(
                    dimension, input_query, agent_response, ground_truth, context
                )

            results.append(
                EvaluationResult(
                    dimension=dimension,
                    score=score,
                    reasoning=reasoning,
                    metadata={"method": "default"},
                )
            )

        # Calculate overall score (weighted average)
        overall_score = np.mean([r.score for r in results])

        return AgentEvaluation(
            input_query=input_query,
            agent_response=agent_response,
            results=results,
            overall_score=float(overall_score),
            timestamp=datetime.utcnow().isoformat(),
        )

    def _default_evaluate(
        self,
        dimension: EvaluationDimension,
        input_query: str,
        agent_response: str,
        ground_truth: Optional[str],
        context: Optional[Dict[str, Any]],
    ) -> tuple[float, str]:
        """Default evaluation logic for each dimension."""
        if dimension == EvaluationDimension.RELEVANCE:
            return self._evaluate_relevance(input_query, agent_response)
        elif dimension == EvaluationDimension.COMPLETENESS:
            return self._evaluate_completeness(
                input_query, agent_response, ground_truth
            )
        elif dimension == EvaluationDimension.COHERENCE:
            return self._evaluate_coherence(agent_response)
        elif dimension == EvaluationDimension.ACCURACY:
            return self._evaluate_accuracy(agent_response, ground_truth)
        elif dimension == EvaluationDimension.HELPFULNESS:
            return self._evaluate_helpfulness(input_query, agent_response)
        else:
            return 0.5, "No default evaluation available for this dimension"

    def _evaluate_relevance(
        self, input_query: str, agent_response: str
    ) -> tuple[float, str]:
        """Evaluate relevance of response to query."""
        # Simple keyword overlap heuristic
        query_words = set(input_query.lower().split())
        response_words = set(agent_response.lower().split())
        overlap = len(query_words & response_words) / max(len(query_words), 1)

        score = min(overlap * 2, 1.0)  # Scale to 0-1
        reasoning = f"Keyword overlap: {overlap:.2%}"
        return score, reasoning

    def _evaluate_completeness(
        self, input_query: str, agent_response: str, ground_truth: Optional[str]
    ) -> tuple[float, str]:
        """Evaluate completeness of response."""
        # Length-based heuristic
        response_length = len(agent_response.split())

        if response_length < 10:
            score = 0.3
            reasoning = "Response is very brief"
        elif response_length < 50:
            score = 0.6
            reasoning = "Response is moderately detailed"
        else:
            score = 0.9
            reasoning = "Response is comprehensive"

        if ground_truth:
            # Compare with ground truth length
            truth_length = len(ground_truth.split())
            length_ratio = response_length / max(truth_length, 1)
            score = min(length_ratio, 1.0)
            reasoning += f" (length ratio vs ground truth: {length_ratio:.2f})"

        return score, reasoning

    def _evaluate_coherence(self, agent_response: str) -> tuple[float, str]:
        """Evaluate coherence of response."""
        # Basic coherence checks
        sentences = agent_response.split(".")
        num_sentences = len([s for s in sentences if s.strip()])

        if num_sentences == 0:
            return 0.0, "No complete sentences"

        # Check for reasonable sentence structure
        avg_sentence_length = len(agent_response.split()) / num_sentences

        if avg_sentence_length < 3:
            score = 0.4
            reasoning = "Sentences are very short, possibly fragmented"
        elif avg_sentence_length > 50:
            score = 0.6
            reasoning = "Sentences are very long, possibly run-on"
        else:
            score = 0.8
            reasoning = "Sentence structure appears balanced"

        return score, reasoning

    def _evaluate_accuracy(
        self, agent_response: str, ground_truth: Optional[str]
    ) -> tuple[float, str]:
        """Evaluate accuracy against ground truth."""
        if not ground_truth:
            return 0.5, "No ground truth provided for accuracy evaluation"

        # Simple word overlap
        response_words = set(agent_response.lower().split())
        truth_words = set(ground_truth.lower().split())

        precision = len(response_words & truth_words) / max(len(response_words), 1)
        recall = len(response_words & truth_words) / max(len(truth_words), 1)

        f1_score = (
            2 * (precision * recall) / (precision + recall)
            if (precision + recall) > 0
            else 0
        )

        reasoning = f"F1 score vs ground truth: {f1_score:.2%} (P={precision:.2%}, R={recall:.2%})"
        return f1_score, reasoning

    def _evaluate_helpfulness(
        self, input_query: str, agent_response: str
    ) -> tuple[float, str]:
        """Evaluate helpfulness of response."""
        # Heuristic: longer, relevant responses tend to be more helpful
        relevance_score, _ = self._evaluate_relevance(input_query, agent_response)
        length_score = min(len(agent_response.split()) / 100, 1.0)

        score = (relevance_score + length_score) / 2
        reasoning = f"Combined relevance ({relevance_score:.2f}) and detail ({length_score:.2f})"
        return score, reasoning

    def batch_evaluate(
        self,
        test_cases: List[Dict[str, Any]],
    ) -> List[AgentEvaluation]:
        """
        Evaluate multiple test cases.

        Args:
            test_cases: List of dicts with 'input', 'response', and optionally 'ground_truth'

        Returns:
            List of evaluation results
        """
        results = []
        for case in test_cases:
            evaluation = self.evaluate(
                input_query=case["input"],
                agent_response=case["response"],
                ground_truth=case.get("ground_truth"),
                context=case.get("context"),
            )
            results.append(evaluation)
        return results

    def export_results(self, evaluations: List[AgentEvaluation], output_file: str):
        """Export evaluation results to JSON."""
        import json

        data = {
            "evaluations": [
                {
                    "input_query": e.input_query,
                    "agent_response": e.agent_response,
                    "overall_score": e.overall_score,
                    "timestamp": e.timestamp,
                    "dimension_scores": {
                        r.dimension.value: {
                            "score": r.score,
                            "reasoning": r.reasoning,
                        }
                        for r in e.results
                    },
                }
                for e in evaluations
            ],
            "summary": {
                "total_evaluations": len(evaluations),
                "average_score": np.mean([e.overall_score for e in evaluations]),
                "dimension_averages": self._compute_dimension_averages(evaluations),
            },
        }

        with open(output_file, "w") as f:
            json.dump(data, f, indent=2)

    def _compute_dimension_averages(
        self, evaluations: List[AgentEvaluation]
    ) -> Dict[str, float]:
        """Compute average scores for each dimension."""
        dimension_scores: Dict[str, List[float]] = {}

        for evaluation in evaluations:
            for result in evaluation.results:
                dim = result.dimension.value
                if dim not in dimension_scores:
                    dimension_scores[dim] = []
                dimension_scores[dim].append(result.score)

        return {dim: np.mean(scores) for dim, scores in dimension_scores.items()}
