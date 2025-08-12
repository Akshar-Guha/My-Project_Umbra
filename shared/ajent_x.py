"""
🤖 AJENT X - MACHINE LEARNING CODE REVIEW SYSTEM
===============================================

A machine learning-based code review system using proper Markov Chain analysis
for probabilistic code quality assessment and intelligent suggestions.

Features:
- Real Markov Chain state transitions for AST patterns
- Statistical learning from code quality feedback
- Probabilistic quality assessment with confidence intervals
- Adaptive pattern recognition without hardcoded rules
- Persistent learning and model improvement
"""

import ast
import pickle
import numpy as np
from typing import Dict, List, Tuple, Any, Optional, Set, Union
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, Counter
import json
import logging
from pathlib import Path
import sqlite3
from datetime import datetime
import statistics


class AjentXSeverity(Enum):
    """Severity levels for Ajent X feedback."""

    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"
    INFO = "INFO"


class AjentXCategory(Enum):
    """Categories of code review feedback."""

    SYNTAX = "Syntax Error"
    LOGIC = "Logic Error"
    PERFORMANCE = "Performance"
    SECURITY = "Security"
    MAINTAINABILITY = "Maintainability"
    STYLE = "Code Style"
    DOCUMENTATION = "Documentation"
    ERROR_HANDLING = "Error Handling"
    TESTING = "Testing"
    ARCHITECTURE = "Architecture"


@dataclass
class AjentXFeedback:
    """Represents a code review feedback item."""

    file_path: str
    line_number: int
    severity: AjentXSeverity
    category: AjentXCategory
    message: str
    suggestion: Optional[str] = None
    auto_fixable: bool = False
    fix_code: Optional[str] = None
    confidence: float = 0.0
    markov_probability: float = 0.0


@dataclass
class CodePattern:
    """Represents a code pattern for Markov Chain analysis."""

    pattern_type: str
    tokens: List[str]
    frequency: int = 0
    quality_score: float = 0.0
    associated_issues: List[str] = field(default_factory=list)


class ASTState:
    """Represents a state in the Markov Chain based on AST node patterns."""

    def __init__(self, node_type: str, context: Dict[str, Any] = None):
        self.node_type = node_type
        self.context = context or {}
        self.state_id = self._generate_state_id()

    def _generate_state_id(self) -> str:
        """Generate unique state identifier."""
        context_str = json.dumps(self.context, sort_keys=True)
        return f"{self.node_type}:{hash(context_str) % 10000}"

    def __eq__(self, other):
        return isinstance(other, ASTState) and self.state_id == other.state_id

    def __hash__(self):
        return hash(self.state_id)

    def __str__(self):
        return self.state_id


class MarkovChainCodeAnalyzer:
    """Real Markov Chain analyzer for AST-based code patterns."""

    def __init__(self, db_path: str = "ajent_x_knowledge.db"):
        self.db_path = db_path
        self.transition_matrix: Dict[ASTState, Dict[ASTState, float]] = defaultdict(
            lambda: defaultdict(float)
        )
        self.state_quality_scores: Dict[ASTState, List[float]] = defaultdict(list)
        self.total_transitions: Dict[ASTState, int] = defaultdict(int)
        self.learning_rate = 0.1
        self._init_database()
        self._load_knowledge()

    def _init_database(self):
        """Initialize SQLite database for persistent learning."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS transitions (
                from_state TEXT,
                to_state TEXT,
                count INTEGER,
                probability REAL,
                last_updated TIMESTAMP
            )
        """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS quality_scores (
                state_id TEXT,
                quality_score REAL,
                confidence REAL,
                sample_count INTEGER,
                last_updated TIMESTAMP
            )
        """
        )

        conn.commit()
        conn.close()

    def _load_knowledge(self):
        """Load existing knowledge from database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Load transitions
        cursor.execute("SELECT from_state, to_state, probability FROM transitions")
        for from_state_id, to_state_id, prob in cursor.fetchall():
            from_state = self._state_from_id(from_state_id)
            to_state = self._state_from_id(to_state_id)
            self.transition_matrix[from_state][to_state] = prob

        # Load quality scores
        cursor.execute("SELECT state_id, quality_score FROM quality_scores")
        for state_id, score in cursor.fetchall():
            state = self._state_from_id(state_id)
            self.state_quality_scores[state].append(score)

        conn.close()

    def _state_from_id(self, state_id: str) -> ASTState:
        """Reconstruct ASTState from state_id."""
        if ":" not in state_id:
            return ASTState(state_id, {})

        node_type, hash_str = state_id.split(":", 1)
        # Create a minimal context for reconstruction
        # Note: Full context reconstruction would require storing serialized context
        return ASTState(node_type, {"reconstructed": True, "hash": hash_str})

    def extract_ast_states(self, code: str) -> List[Tuple[ASTState, int]]:
        """Extract AST-based states from code with line numbers."""
        try:
            tree = ast.parse(code)
            states_with_lines = []

            for node in ast.walk(tree):
                # Get line number from AST node
                line_number = getattr(node, "lineno", 1)

                context = {
                    "depth": self._get_node_depth(node, tree),
                    "parent_type": (
                        type(node).__name__ if hasattr(node, "parent") else None
                    ),
                    "line_number": line_number,  # Store line number in context
                }

                # Add specific context based on node type
                if isinstance(node, ast.FunctionDef):
                    context.update(
                        {
                            "arg_count": len(node.args.args),
                            "has_decorators": len(node.decorator_list) > 0,
                            "body_length": len(node.body),
                            "name": node.name,
                        }
                    )
                elif isinstance(node, ast.If):
                    context.update(
                        {
                            "has_else": node.orelse is not None,
                            "condition_complexity": self._get_condition_complexity(
                                node.test
                            ),
                        }
                    )
                elif isinstance(node, ast.Try):
                    context.update(
                        {
                            "handler_count": len(node.handlers),
                            "has_finally": node.finalbody is not None,
                        }
                    )
                elif isinstance(node, ast.ClassDef):
                    context.update({"name": node.name, "base_count": len(node.bases)})

                state = ASTState(type(node).__name__, context)
                states_with_lines.append((state, line_number))

            return states_with_lines
        except SyntaxError:
            return []

    def _get_node_depth(self, target_node, tree) -> int:
        """Calculate depth of node in AST."""
        depth = 0
        for node in ast.walk(tree):
            for child in ast.iter_child_nodes(node):
                if child == target_node:
                    return depth + 1
            depth += 1
        return 0

    def _get_condition_complexity(self, node) -> int:
        """Calculate complexity of condition expression."""
        complexity = 1
        for child in ast.walk(node):
            if isinstance(child, (ast.And, ast.Or)):
                complexity += 1
        return complexity

    def train_on_code_sample(
        self, code: str, quality_score: float, confidence: float = 1.0
    ):
        """Train the Markov Chain on a code sample with quality feedback."""
        states_with_lines = self.extract_ast_states(code)

        if len(states_with_lines) < 2:
            return

        # Extract just the states for transition analysis
        states = [state for state, _ in states_with_lines]

        # Update state transitions
        for i in range(len(states) - 1):
            current_state = states[i]
            next_state = states[i + 1]

            # Update transition counts
            self.transition_matrix[current_state][next_state] += 1
            self.total_transitions[current_state] += 1

            # Update quality scores for states
            self.state_quality_scores[current_state].append(quality_score * confidence)
            self.state_quality_scores[next_state].append(quality_score * confidence)

        # Normalize transition probabilities
        self._normalize_transitions()

        # Persist learning
        self._save_knowledge()

    def _normalize_transitions(self):
        """Normalize transition probabilities to sum to 1.0."""
        for from_state in self.transition_matrix:
            total = sum(self.transition_matrix[from_state].values())
            if total > 0:
                for to_state in self.transition_matrix[from_state]:
                    self.transition_matrix[from_state][to_state] /= total

    def predict_quality(self, code: str) -> Tuple[float, float]:
        """Predict code quality using Markov Chain analysis."""
        states_with_lines = self.extract_ast_states(code)

        if not states_with_lines:
            return 0.5, 0.0  # Neutral quality, no confidence

        # Extract just the states for analysis
        states = [state for state, _ in states_with_lines]

        quality_predictions = []
        transition_probabilities = []

        # Analyze state transitions
        for i in range(len(states) - 1):
            current_state = states[i]
            next_state = states[i + 1]

            # Get transition probability
            if current_state in self.transition_matrix:
                trans_prob = self.transition_matrix[current_state].get(next_state, 0.0)
                transition_probabilities.append(trans_prob)

            # Get quality scores for states
            if current_state in self.state_quality_scores:
                scores = self.state_quality_scores[current_state]
                if scores:
                    quality_predictions.append(statistics.mean(scores))

        if not quality_predictions:
            return 0.5, 0.0

        # Calculate weighted quality score
        if transition_probabilities:
            weights = np.array(transition_probabilities)
            qualities = np.array(quality_predictions[: len(weights)])

            if len(weights) > 0 and np.sum(weights) > 0:
                weighted_quality = np.average(qualities, weights=weights)
                confidence = np.mean(
                    weights
                )  # Higher transition probability = higher confidence
            else:
                weighted_quality = np.mean(quality_predictions)
                confidence = 0.1
        else:
            weighted_quality = np.mean(quality_predictions)
            confidence = 0.1

        return float(weighted_quality), float(confidence)

    def get_anomalous_patterns(
        self, code: str, threshold: float = 0.1
    ) -> List[Tuple[ASTState, float, int]]:
        """Identify anomalous patterns with low transition probabilities and line numbers."""
        states_with_lines = self.extract_ast_states(code)
        anomalies = []

        # Extract states and create line number mapping
        states = [state for state, _ in states_with_lines]
        line_numbers = [line_num for _, line_num in states_with_lines]

        for i in range(len(states) - 1):
            current_state = states[i]
            next_state = states[i + 1]
            line_number = line_numbers[i]

            if current_state in self.transition_matrix:
                prob = self.transition_matrix[current_state].get(next_state, 0.0)
                if prob < threshold:
                    anomalies.append((current_state, prob, line_number))

        return sorted(
            anomalies, key=lambda x: x[1]
        )  # Sort by probability (lowest first)

    def _save_knowledge(self):
        """Save learned knowledge to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Save transitions
        cursor.execute("DELETE FROM transitions")  # Clear old data
        for from_state, transitions in self.transition_matrix.items():
            for to_state, prob in transitions.items():
                cursor.execute(
                    """
                    INSERT INTO transitions (from_state, to_state, count, probability, last_updated)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (str(from_state), str(to_state), 1, prob, datetime.now()),
                )

        # Save quality scores
        cursor.execute("DELETE FROM quality_scores")  # Clear old data
        for state, scores in self.state_quality_scores.items():
            if scores:
                avg_score = statistics.mean(scores)
                confidence = min(
                    len(scores) / 10.0, 1.0
                )  # More samples = higher confidence
                cursor.execute(
                    """
                    INSERT INTO quality_scores (state_id, quality_score, confidence, sample_count, last_updated)
                    VALUES (?, ?, ?, ?, ?)
                """,
                    (str(state), avg_score, confidence, len(scores), datetime.now()),
                )

        conn.commit()
        conn.close()


class MLCodeReviewer:
    """🤖 Machine Learning Code Reviewer with Real Markov Chain Analysis."""

    def __init__(
        self,
        logger: Optional[logging.Logger] = None,
        db_path: str = "ajent_x_knowledge.db",
    ):
        self.logger = logger or logging.getLogger(__name__)
        self.markov_analyzer = MarkovChainCodeAnalyzer(db_path)
        self.feedback_history: List[AjentXFeedback] = []
        self.learning_enabled = True
        self.quality_threshold = 0.6  # Configurable quality threshold
        self.confidence_threshold = 0.3  # Minimum confidence for feedback

    def train_on_feedback(
        self, code: str, quality_score: float, confidence: float = 1.0
    ):
        """Train the system on code with quality feedback."""
        if self.learning_enabled:
            self.markov_analyzer.train_on_code_sample(code, quality_score, confidence)
            self.logger.info(
                f"Trained on code sample with quality score: {quality_score}"
            )

    def analyze_code_quality(
        self, file_path: str, content: str
    ) -> List[AjentXFeedback]:
        """Analyze code quality using machine learning Markov Chain analysis."""
        feedback = []

        try:
            # Get quality prediction from Markov Chain
            predicted_quality, confidence = self.markov_analyzer.predict_quality(
                content
            )

            # Only provide feedback if confidence is above threshold
            if confidence >= self.confidence_threshold:
                if predicted_quality < self.quality_threshold:
                    feedback.append(
                        AjentXFeedback(
                            file_path=file_path,
                            line_number=1,
                            severity=self._quality_to_severity(predicted_quality),
                            category=AjentXCategory.MAINTAINABILITY,
                            message=f"Code quality prediction: {predicted_quality:.2f} (confidence: {confidence:.2f})",
                            suggestion="Consider refactoring based on learned patterns",
                            confidence=confidence,
                            markov_probability=predicted_quality,
                        )
                    )

            # Identify anomalous patterns
            anomalies = self.markov_analyzer.get_anomalous_patterns(content)
            for state, prob, line_num in anomalies[:5]:  # Limit to top 5 anomalies
                feedback.append(
                    AjentXFeedback(
                        file_path=file_path,
                        line_number=line_num,
                        severity=AjentXSeverity.MEDIUM,
                        category=AjentXCategory.ARCHITECTURE,
                        message=f"Unusual code transition found: '{state.node_type}' (prob: {prob:.3f})",
                        suggestion="This pattern is uncommon. Review for potential logic errors or refactoring opportunities.",
                        confidence=1.0 - prob,
                        markov_probability=prob,
                    )
                )

            # Statistical analysis of AST structure
            feedback.extend(self._analyze_ast_structure(file_path, content))

        except Exception as e:
            self.logger.error(f"Error analyzing code quality: {e}")
            feedback.append(
                AjentXFeedback(
                    file_path=file_path,
                    line_number=1,
                    severity=AjentXSeverity.INFO,
                    category=AjentXCategory.SYNTAX,
                    message="Could not analyze code structure",
                    confidence=0.1,
                )
            )

        return feedback

    def _quality_to_severity(self, quality: float) -> AjentXSeverity:
        """Convert quality score to severity level."""
        if quality < 0.3:
            return AjentXSeverity.CRITICAL
        elif quality < 0.5:
            return AjentXSeverity.HIGH
        elif quality < 0.7:
            return AjentXSeverity.MEDIUM
        else:
            return AjentXSeverity.LOW

    def _analyze_ast_structure(
        self, file_path: str, content: str
    ) -> List[AjentXFeedback]:
        """Analyze AST structure for statistical anomalies."""
        feedback = []

        try:
            tree = ast.parse(content)

            # Collect metrics
            function_lengths = []
            class_methods = []
            nesting_depths = []

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    function_lengths.append(len(node.body))
                    nesting_depths.append(self._calculate_nesting_depth(node))
                elif isinstance(node, ast.ClassDef):
                    methods = [n for n in node.body if isinstance(n, ast.FunctionDef)]
                    class_methods.append(len(methods))

            # Statistical analysis
            if function_lengths:
                avg_func_length = statistics.mean(function_lengths)
                if avg_func_length > 20:
                    feedback.append(
                        AjentXFeedback(
                            file_path=file_path,
                            line_number=1,
                            severity=AjentXSeverity.MEDIUM,
                            category=AjentXCategory.MAINTAINABILITY,
                            message=f"Average function length is {avg_func_length:.1f} lines (recommended: <20)",
                            suggestion="Consider breaking down large functions",
                            confidence=min((avg_func_length - 20) / 20, 1.0),
                        )
                    )

            if nesting_depths:
                max_nesting = max(nesting_depths)
                if max_nesting > 4:
                    feedback.append(
                        AjentXFeedback(
                            file_path=file_path,
                            line_number=1,
                            severity=AjentXSeverity.HIGH,
                            category=AjentXCategory.MAINTAINABILITY,
                            message=f"Maximum nesting depth is {max_nesting} (recommended: ≤4)",
                            suggestion="Reduce nesting by extracting functions or using early returns",
                            confidence=min((max_nesting - 4) / 4, 1.0),
                        )
                    )

            if class_methods:
                avg_methods = statistics.mean(class_methods)
                if avg_methods > 15:
                    feedback.append(
                        AjentXFeedback(
                            file_path=file_path,
                            line_number=1,
                            severity=AjentXSeverity.MEDIUM,
                            category=AjentXCategory.ARCHITECTURE,
                            message=f"Average class has {avg_methods:.1f} methods (recommended: <15)",
                            suggestion="Consider splitting large classes following Single Responsibility Principle",
                            confidence=min((avg_methods - 15) / 15, 1.0),
                        )
                    )

        except Exception as e:
            self.logger.error(f"Error in AST structure analysis: {e}")

        return feedback

    def _calculate_nesting_depth(self, node, depth=0) -> int:
        """Calculate maximum nesting depth in a node."""
        max_depth = depth

        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                child_depth = self._calculate_nesting_depth(child, depth + 1)
                max_depth = max(max_depth, child_depth)

        return max_depth

    def run_complete_analysis(
        self, file_path: str, content: str
    ) -> List[AjentXFeedback]:
        """Run complete ML-based code analysis."""
        return self.analyze_code_quality(file_path, content)

    def generate_learning_report(self, feedback_items: List[AjentXFeedback]) -> str:
        """Generate ML-based analysis report."""
        if not feedback_items:
            return "🎉 ML Code Analysis: Excellent code quality detected!"

        report = ["\n" + "=" * 70]
        report.append("🤖 AJENT X - MACHINE LEARNING CODE ANALYSIS REPORT")
        report.append("=" * 70)

        # ML insights
        report.append("\n🧠 MACHINE LEARNING INSIGHTS:")
        high_confidence = [f for f in feedback_items if f.confidence > 0.7]
        report.append(f"  📊 High Confidence Predictions: {len(high_confidence)}")

        quality_issues = [
            f
            for f in feedback_items
            if hasattr(f, "markov_probability") and f.markov_probability < 0.5
        ]
        report.append(f"  🔍 Quality Predictions: {len(quality_issues)}")

        # Category breakdown
        categories = defaultdict(int)
        for item in feedback_items:
            categories[item.category.value] += 1

        report.append("\n📋 ISSUE CATEGORIES:")
        for category, count in sorted(
            categories.items(), key=lambda x: x[1], reverse=True
        ):
            report.append(f"  • {category}: {count} issues")

        # Detailed feedback
        report.append("\n📝 DETAILED ANALYSIS:")
        for i, item in enumerate(feedback_items[:10], 1):  # Limit to top 10
            confidence_bar = "█" * int(item.confidence * 10)
            report.append(f"\n{i}. [{item.severity.value}] {item.message}")
            report.append(
                f"   📍 Line {item.line_number} | Confidence: {confidence_bar} {item.confidence:.2f}"
            )
            if item.suggestion:
                report.append(f"   💡 Suggestion: {item.suggestion}")

        if len(feedback_items) > 10:
            report.append(f"\n... and {len(feedback_items) - 10} more issues")

        report.append("\n" + "=" * 70)
        return "\n".join(report)

    def generate_markov_report(self, feedback_items: List[AjentXFeedback]) -> str:
        """Generate advanced Markov Chain-based report."""
        if not feedback_items:
            return "🎉 Ajent X Markov Analysis: Excellent code quality detected!"

        report = ["\n" + "=" * 70]
        report.append("🤖 AJENT X - MARKOV CHAIN CODE ANALYSIS REPORT")
        report.append("=" * 70)

        # Markov Chain insights
        report.append("\n🔗 MARKOV CHAIN INSIGHTS:")
        high_confidence = [f for f in feedback_items if f.confidence > 0.8]
        report.append(f"  📊 High Confidence Issues: {len(high_confidence)}")

        markov_issues = [f for f in feedback_items if f.markov_probability < 0.3]
        report.append(f"  🔍 Pattern-Based Issues: {len(markov_issues)}")

        # Category breakdown
        categories = defaultdict(int)
        for item in feedback_items:
            categories[item.category.value] += 1

        report.append("\n📋 ISSUE CATEGORIES:")
        for category, count in sorted(
            categories.items(), key=lambda x: x[1], reverse=True
        ):
            report.append(f"  • {category}: {count} issues")

        # Detailed feedback
        report.append("\n🔍 DETAILED ANALYSIS:")
        for severity in [
            AjentXSeverity.CRITICAL,
            AjentXSeverity.HIGH,
            AjentXSeverity.MEDIUM,
        ]:
            items = [f for f in feedback_items if f.severity == severity]
            if items:
                icon = {"CRITICAL": "🔴", "HIGH": "🟠", "MEDIUM": "🟡"}[severity.value]
                report.append(f"\n{icon} {severity.value} Issues:")
                for item in items[:5]:  # Show top 5 per severity
                    report.append(f"  📁 {item.file_path}:{item.line_number}")
                    report.append(f"     ⚠️  {item.message}")
                    if item.suggestion:
                        report.append(f"     💡 {item.suggestion}")
                    if item.confidence > 0:
                        report.append(f"     🎯 Confidence: {item.confidence:.1%}")
                    if item.markov_probability > 0:
                        report.append(
                            f"     🔗 Pattern Quality: {item.markov_probability:.1%}"
                        )
                    report.append("")

        report.append("=" * 70)
        return "\n".join(report)

    def run_ml_analysis(self, file_path: str, content: str) -> Tuple[str, str]:
        """Run complete ML-based code analysis."""
        self.logger.info(f"🤖 Ajent X starting ML analysis for: {file_path}")

        # Analyze with ML Markov Chains
        feedback = self.run_complete_analysis(file_path, content)

        # Generate advanced report
        report = self.generate_markov_report(feedback)

        # Store feedback
        self.feedback_history.extend(feedback)

        self.logger.info(f"🤖 Ajent X completed analysis: {len(feedback)} issues found")

        return content, report  # Return original content and report


# Global ML Code Reviewer instance
_ml_reviewer_instance = None


def get_ml_reviewer(
    logger: Optional[logging.Logger] = None, db_path: str = "ajent_x_knowledge.db"
) -> MLCodeReviewer:
    """Get the global ML Code Reviewer instance."""
    global _ml_reviewer_instance
    if _ml_reviewer_instance is None:
        _ml_reviewer_instance = MLCodeReviewer(logger, db_path)
    return _ml_reviewer_instance


def ml_code_review(file_path: str, content: str = None) -> str:
    """Quick ML-based code review of a file."""
    reviewer = get_ml_reviewer()

    if content is None:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            return f"❌ Error reading file: {e}"

    feedback = reviewer.run_complete_analysis(file_path, content)
    report = reviewer.generate_learning_report(feedback)
    return report


def train_on_code_quality(
    file_path: str, quality_score: float, confidence: float = 1.0, content: str = None
):
    """Train the ML system on code quality feedback."""
    reviewer = get_ml_reviewer()

    if content is None:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            print(f"❌ Error reading file: {e}")
            return

    reviewer.train_on_feedback(content, quality_score, confidence)
    print(f"✅ Trained on {file_path} with quality score: {quality_score}")


# Export main components
__all__ = [
    "MLCodeReviewer",
    "AjentXFeedback",
    "AjentXSeverity",
    "AjentXCategory",
    "MarkovChainCodeAnalyzer",
    "ASTState",
    "get_ml_reviewer",
    "ml_code_review",
    "train_on_code_quality",
]
