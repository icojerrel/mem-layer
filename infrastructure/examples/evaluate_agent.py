"""Example: Evaluate agent responses."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from infrastructure.refinement.evaluator import (
    AgentEvaluator,
    EvaluationDimension,
)


def evaluate_agent_responses():
    """Demonstrate agent response evaluation."""

    # Initialize evaluator
    evaluator = AgentEvaluator(
        dimensions=[
            EvaluationDimension.RELEVANCE,
            EvaluationDimension.ACCURACY,
            EvaluationDimension.COMPLETENESS,
            EvaluationDimension.COHERENCE,
            EvaluationDimension.HELPFULNESS,
        ]
    )

    # Define test cases
    test_cases = [
        {
            "input": "What is the capital of France?",
            "response": "The capital of France is Paris, a major European city known for its art, culture, and iconic landmarks like the Eiffel Tower.",
            "ground_truth": "Paris",
        },
        {
            "input": "Explain what machine learning is.",
            "response": "Machine learning is a subset of artificial intelligence that enables systems to learn and improve from experience without being explicitly programmed.",
            "ground_truth": "Machine learning is a method of data analysis that automates analytical model building using algorithms that iteratively learn from data.",
        },
        {
            "input": "How do I make coffee?",
            "response": "To make coffee, add ground coffee to a filter, pour hot water over it, and let it brew for a few minutes.",
            "ground_truth": "Measure coffee grounds, place in filter, heat water to 195-205°F, pour water over grounds, let steep 4-5 minutes, serve.",
        },
        {
            "input": "What is the weather like today?",
            "response": "I don't have access to real-time weather data.",
            "ground_truth": None,  # No ground truth for this query
        },
    ]

    print("\n" + "=" * 60)
    print("🎯 AGENT EVALUATION DEMO")
    print("=" * 60)

    # Evaluate each test case
    evaluations = []
    for i, case in enumerate(test_cases, 1):
        print(f"\n📝 Test Case {i}:")
        print(f"Query: {case['input']}")
        print(f"Response: {case['response'][:80]}...")

        evaluation = evaluator.evaluate(
            input_query=case["input"],
            agent_response=case["response"],
            ground_truth=case.get("ground_truth"),
        )

        evaluations.append(evaluation)

        print(f"\n Overall Score: {evaluation.overall_score:.2f}")
        print("Dimension Scores:")
        for result in evaluation.results:
            print(f"  - {result.dimension.value}: {result.score:.2f}")
            print(f"    Reasoning: {result.reasoning}")

    # Export results
    output_dir = Path("./output")
    output_dir.mkdir(exist_ok=True)

    evaluator.export_results(evaluations, str(output_dir / "evaluations.json"))

    print("\n" + "=" * 60)
    print("📊 SUMMARY")
    print("=" * 60)
    print(f"Total Evaluations: {len(evaluations)}")
    print(f"Average Overall Score: {sum(e.overall_score for e in evaluations) / len(evaluations):.2f}")
    print(f"\nResults exported to: {output_dir / 'evaluations.json'}")
    print("=" * 60)


if __name__ == "__main__":
    evaluate_agent_responses()
