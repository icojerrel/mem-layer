"""Automated prompt optimization and refinement."""

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple

import numpy as np


@dataclass
class PromptVariant:
    """Represents a prompt variant with performance metrics."""

    prompt: str
    version: int
    performance_score: float
    test_count: int
    metadata: Dict[str, Any]


class PromptOptimizer:
    """Optimizes prompts through systematic testing and refinement."""

    def __init__(
        self,
        evaluation_function: Callable[[str, str], float],
        optimization_strategy: str = "hillclimbing",
    ):
        """
        Initialize prompt optimizer.

        Args:
            evaluation_function: Function that takes (prompt, test_input) and returns score
            optimization_strategy: Strategy for optimization (hillclimbing, genetic, etc.)
        """
        self.evaluation_function = evaluation_function
        self.optimization_strategy = optimization_strategy
        self.variants: List[PromptVariant] = []
        self.best_prompt: Optional[PromptVariant] = None

    def optimize(
        self,
        base_prompt: str,
        test_cases: List[str],
        num_iterations: int = 10,
        num_variants_per_iteration: int = 3,
    ) -> PromptVariant:
        """
        Optimize a prompt using test cases.

        Args:
            base_prompt: Initial prompt to optimize
            test_cases: List of test inputs
            num_iterations: Number of optimization iterations
            num_variants_per_iteration: Variants to try per iteration

        Returns:
            Best performing prompt variant
        """
        current_prompt = base_prompt
        current_score = self._evaluate_prompt(current_prompt, test_cases)

        self.variants.append(
            PromptVariant(
                prompt=current_prompt,
                version=0,
                performance_score=current_score,
                test_count=len(test_cases),
                metadata={"is_base": True},
            )
        )

        for iteration in range(num_iterations):
            # Generate variants
            variants = self._generate_variants(
                current_prompt, num_variants_per_iteration
            )

            # Evaluate variants
            best_variant = None
            best_variant_score = current_score

            for variant in variants:
                score = self._evaluate_prompt(variant, test_cases)

                variant_obj = PromptVariant(
                    prompt=variant,
                    version=iteration + 1,
                    performance_score=score,
                    test_count=len(test_cases),
                    metadata={"iteration": iteration},
                )
                self.variants.append(variant_obj)

                if score > best_variant_score:
                    best_variant = variant
                    best_variant_score = score

            # Update current prompt if we found a better variant
            if best_variant:
                current_prompt = best_variant
                current_score = best_variant_score

        # Find overall best
        self.best_prompt = max(self.variants, key=lambda v: v.performance_score)
        return self.best_prompt

    def _evaluate_prompt(self, prompt: str, test_cases: List[str]) -> float:
        """Evaluate a prompt against test cases."""
        scores = []
        for test_case in test_cases:
            score = self.evaluation_function(prompt, test_case)
            scores.append(score)
        return float(np.mean(scores))

    def _generate_variants(self, base_prompt: str, num_variants: int) -> List[str]:
        """Generate prompt variants using various strategies."""
        variants = []

        # Strategy 1: Add specificity
        variants.append(f"{base_prompt}\n\nBe specific and detailed in your response.")

        # Strategy 2: Add structure
        variants.append(
            f"{base_prompt}\n\nProvide your response in the following format:\n"
            "1. Summary\n2. Details\n3. Conclusion"
        )

        # Strategy 3: Add examples
        variants.append(f"{base_prompt}\n\nProvide examples to illustrate your points.")

        # Strategy 4: Add constraints
        variants.append(f"{base_prompt}\n\nLimit your response to 200 words.")

        # Strategy 5: Change tone
        variants.append(f"{base_prompt}\n\nUse a professional and formal tone.")

        # Strategy 6: Add context
        variants.append(
            f"Context: You are an expert assistant.\n\n{base_prompt}\n\n"
            "Leverage your expertise in your response."
        )

        # Strategy 7: Reorder components
        if "\n\n" in base_prompt:
            parts = base_prompt.split("\n\n")
            if len(parts) > 1:
                variants.append("\n\n".join(reversed(parts)))

        # Return requested number of variants
        return variants[:num_variants]

    def get_optimization_report(self) -> Dict[str, Any]:
        """Generate a report on the optimization process."""
        if not self.variants:
            return {"error": "No variants tested yet"}

        scores = [v.performance_score for v in self.variants]

        return {
            "total_variants_tested": len(self.variants),
            "best_score": max(scores),
            "worst_score": min(scores),
            "average_score": np.mean(scores),
            "improvement": max(scores) - scores[0],  # vs base prompt
            "best_prompt": self.best_prompt.prompt if self.best_prompt else None,
            "score_progression": [
                {
                    "version": v.version,
                    "score": v.performance_score,
                    "prompt_preview": v.prompt[:100] + "...",
                }
                for v in self.variants
            ],
        }

    def export_report(self, output_file: str):
        """Export optimization report to JSON."""
        import json

        with open(output_file, "w") as f:
            json.dump(self.get_optimization_report(), f, indent=2)


class PromptTemplate:
    """Template-based prompt construction with variable substitution."""

    def __init__(self, template: str):
        """
        Initialize with a prompt template.

        Args:
            template: Prompt template with {variable} placeholders
        """
        self.template = template
        self.variables = self._extract_variables()

    def _extract_variables(self) -> List[str]:
        """Extract variable names from template."""
        import re

        return re.findall(r"\{(\w+)\}", self.template)

    def render(self, **kwargs) -> str:
        """
        Render the template with provided variables.

        Args:
            **kwargs: Variable values

        Returns:
            Rendered prompt
        """
        return self.template.format(**kwargs)

    def validate(self, **kwargs) -> Tuple[bool, List[str]]:
        """
        Validate that all required variables are provided.

        Args:
            **kwargs: Variable values

        Returns:
            (is_valid, missing_variables)
        """
        provided = set(kwargs.keys())
        required = set(self.variables)
        missing = required - provided

        return len(missing) == 0, list(missing)

    def get_variants(self, variable_options: Dict[str, List[str]]) -> List[str]:
        """
        Generate all combinations of variable values.

        Args:
            variable_options: Dict mapping variable names to lists of possible values

        Returns:
            List of rendered prompts for all combinations
        """
        from itertools import product

        # Get all combinations
        keys = list(variable_options.keys())
        values = [variable_options[k] for k in keys]

        variants = []
        for combination in product(*values):
            kwargs = dict(zip(keys, combination))
            variants.append(self.render(**kwargs))

        return variants


# Common prompt patterns
PROMPT_PATTERNS = {
    "zero_shot": "{task}\n\nProvide your response:",
    "few_shot": "{task}\n\nExamples:\n{examples}\n\nNow, provide your response:",
    "chain_of_thought": "{task}\n\nLet's think step by step:\n1. ",
    "structured_output": (
        "{task}\n\n"
        "Provide your response in the following JSON format:\n"
        "{output_schema}"
    ),
    "role_based": "You are {role}.\n\n{task}\n\nProvide your response:",
}
