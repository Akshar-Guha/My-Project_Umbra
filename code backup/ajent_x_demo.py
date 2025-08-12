#!/usr/bin/env python3
"""
🤖 AJENT X LIVE DEMONSTRATION
============================

This script demonstrates Ajent X's Markov Chain-powered code review
capabilities on your actual codebase.
"""

import os
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))


def demonstrate_ajent_x():
    """Demonstrate Ajent X's capabilities on real code files."""

    print("🤖 AJENT X - LIVE DEMONSTRATION")
    print("=" * 60)
    print("Initializing Markov Chain Code Reviewer...")

    # Import Ajent X components
    try:
        from shared.ajent_x import (
            AjentXCodeReviewer,
            AjentXSeverity,
            AjentXCategory,
            get_ajent_x,
        )

        print("✅ Ajent X modules loaded successfully!")
    except ImportError as e:
        print(f"❌ Error importing Ajent X: {e}")
        return

    # Initialize Ajent X
    ajent_x = get_ajent_x()
    print("🔗 Markov Chain analyzer initialized!")

    # Files to analyze
    target_files = [
        "services/user_service/main.py",
        "services/business_service/main.py",
        "services/recommendation_service/main.py",
        "shared/logging_config.py",
        "shared/exceptions.py",
    ]

    print(f"\n🎯 Analyzing {len(target_files)} files with Markov Chain logic...")

    all_feedback = []

    for file_path in target_files:
        full_path = project_root / file_path

        if not full_path.exists():
            print(f"⚠️  Skipping {file_path} (file not found)")
            continue

        print(f"\n📁 Analyzing: {file_path}")
        print("-" * 40)

        try:
            # Read file content
            with open(full_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Run Markov Chain analysis
            feedback = ajent_x.analyze_code_with_markov(str(full_path), content)
            all_feedback.extend(feedback)

            # Show immediate feedback for this file
            if feedback:
                print(f"🔍 Found {len(feedback)} issues:")
                for item in feedback[:3]:  # Show top 3 issues
                    severity_icon = {
                        "CRITICAL": "🔴",
                        "HIGH": "🟠",
                        "MEDIUM": "🟡",
                        "LOW": "🔵",
                        "INFO": "⚪",
                    }.get(item.severity.value, "❓")

                    print(f"  {severity_icon} Line {item.line_number}: {item.message}")
                    if item.suggestion:
                        print(f"     💡 {item.suggestion}")
                    if item.confidence > 0:
                        print(f"     🎯 Confidence: {item.confidence:.1%}")
                    print()
            else:
                print("✅ No issues found - excellent code quality!")

        except Exception as e:
            print(f"❌ Error analyzing {file_path}: {e}")

    # Generate comprehensive report
    print("\n" + "=" * 60)
    print("🤖 AJENT X - COMPREHENSIVE MARKOV ANALYSIS REPORT")
    print("=" * 60)

    if all_feedback:
        report = ajent_x.generate_markov_report(all_feedback)
        print(report)

        # Show Markov Chain insights
        print("\n🔗 MARKOV CHAIN PATTERN INSIGHTS:")
        print("-" * 40)

        # Analyze patterns by category
        from collections import defaultdict

        category_stats = defaultdict(int)
        confidence_stats = []

        for feedback in all_feedback:
            category_stats[feedback.category.value] += 1
            if feedback.confidence > 0:
                confidence_stats.append(feedback.confidence)

        print(f"📊 Total Issues Analyzed: {len(all_feedback)}")
        print(
            f"🎯 Average Confidence: {sum(confidence_stats)/len(confidence_stats):.1%}"
            if confidence_stats
            else "🎯 Average Confidence: N/A"
        )

        print(f"\n📋 Top Issue Categories:")
        for category, count in sorted(
            category_stats.items(), key=lambda x: x[1], reverse=True
        )[:5]:
            print(f"  • {category}: {count} issues")

        # Show learning insights
        print(f"\n🧠 MARKOV LEARNING INSIGHTS:")
        print(
            f"  🔄 Patterns Learned: {len(ajent_x.markov_analyzer.pattern_frequencies)}"
        )
        print(
            f"  📈 Transition Matrix Size: {len(ajent_x.markov_analyzer.transition_matrix)}"
        )

        # Show top problematic patterns
        if ajent_x.markov_analyzer.quality_patterns:
            low_quality = [
                (pattern, score)
                for pattern, score in ajent_x.markov_analyzer.quality_patterns.items()
                if score < 0.4
            ]
            if low_quality:
                print(f"\n⚠️  PROBLEMATIC PATTERNS DETECTED:")
                for pattern, score in sorted(low_quality, key=lambda x: x[1])[:3]:
                    print(f"  🔴 {pattern.replace('→', ' → ')} (Quality: {score:.1%})")
    else:
        print("🎉 AMAZING! No issues found across all analyzed files!")
        print("Your codebase demonstrates excellent quality patterns!")

    print("\n" + "=" * 60)
    print("🤖 Ajent X Analysis Complete!")
    print("=" * 60)


def demonstrate_live_review():
    """Demonstrate live code review on a specific file."""
    print("\n🔴 LIVE CODE REVIEW DEMONSTRATION")
    print("=" * 50)

    # Let's create a sample problematic code for demonstration
    sample_code = """
def bad_function():
    try:
        print("This is bad practice")
        result = eval("1 + 1")  # Security risk
        data = []
        for i in range(len(some_list)):  # Inefficient
            data.append(some_list[i])
    except:  # Bare except
        pass
    return result

def another_function():
    global global_var  # Anti-pattern
    if True:
        if True:
            if True:  # Deep nesting
                print("Too nested")
"""

    print("📝 Analyzing sample problematic code...")

    try:
        from shared.ajent_x import get_ajent_x

        ajent_x = get_ajent_x()

        # Analyze the sample code
        feedback = ajent_x.analyze_code_with_markov("sample_code.py", sample_code)

        print(f"\n🔍 Ajent X detected {len(feedback)} issues:")
        print("-" * 30)

        for i, item in enumerate(feedback, 1):
            severity_icon = {
                "CRITICAL": "🔴",
                "HIGH": "🟠",
                "MEDIUM": "🟡",
                "LOW": "🔵",
            }.get(item.severity.value, "❓")

            print(f"{i}. {severity_icon} {item.severity.value} - {item.category.value}")
            print(f"   📍 Line {item.line_number}: {item.message}")
            if item.suggestion:
                print(f"   💡 Suggestion: {item.suggestion}")
            if item.confidence > 0:
                print(f"   🎯 Confidence: {item.confidence:.1%}")
            if item.markov_probability > 0:
                print(f"   🔗 Pattern Quality: {item.markov_probability:.1%}")
            print()

    except Exception as e:
        print(f"❌ Error in live demonstration: {e}")


if __name__ == "__main__":
    print("🚀 Starting Ajent X Live Demonstration...")
    print()

    # Run main demonstration
    demonstrate_ajent_x()

    # Run live review demonstration
    demonstrate_live_review()

    print("\n🎉 Ajent X demonstration complete!")
    print("Ready for production code review! 🤖✨")
