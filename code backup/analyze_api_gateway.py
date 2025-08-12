#!/usr/bin/env python3
"""
Ajent X Analysis Script for API Gateway Debugging
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from shared.ajent_x import MLCodeReviewer


def main():
    print("🤖 AJENT X - API GATEWAY DEBUGGING ANALYSIS")
    print("=" * 70)

    # Read the API gateway code
    api_gateway_path = "services/api_gateway/main.py"
    try:
        with open(api_gateway_path, "r", encoding="utf-8") as f:
            api_gateway_code = f.read()
    except FileNotFoundError:
        print(f"❌ Error: Could not find {api_gateway_path}")
        return

    # Initialize Ajent X ML Code Reviewer
    print("🔧 Initializing Ajent X ML Code Reviewer...")
    reviewer = MLCodeReviewer()

    # Analyze the code
    print(f"🔍 Analyzing {api_gateway_path}...")
    print("=" * 70)

    try:
        feedback = reviewer.analyze_code_quality(api_gateway_path, api_gateway_code)

        if feedback:
            print(f"📊 ANALYSIS COMPLETE: Found {len(feedback)} issues")
            print()

            # Sort by severity (Critical -> High -> Medium -> Low)
            severity_order = {
                "CRITICAL": 0,
                "HIGH": 1,
                "MEDIUM": 2,
                "LOW": 3,
                "INFO": 4,
            }
            feedback.sort(key=lambda x: severity_order.get(x.severity.value, 5))

            for i, item in enumerate(feedback, 1):
                severity_emoji = {
                    "CRITICAL": "🚨",
                    "HIGH": "⚠️",
                    "MEDIUM": "⚡",
                    "LOW": "💡",
                    "INFO": "ℹ️",
                }.get(item.severity.value, "📝")

                print(
                    f"{i}. {severity_emoji} [{item.severity.value}] Line {item.line_number}"
                )
                print(f"   📂 Category: {item.category.value}")
                print(f"   📝 Issue: {item.message}")

                if item.suggestion:
                    print(f"   💡 Suggestion: {item.suggestion}")
                if item.confidence > 0:
                    confidence_bar = "█" * int(item.confidence * 10)
                    print(f"   🎯 Confidence: {confidence_bar} {item.confidence:.1%}")
                if item.markov_probability > 0:
                    print(f"   🔗 Pattern Quality: {item.markov_probability:.1%}")
                print()

            # Generate ML report
            print("🧠 AJENT X ML ANALYSIS REPORT:")
            print("=" * 70)
            ml_report = reviewer.generate_learning_report(feedback)
            print(ml_report)

        else:
            print("🎉 Ajent X Analysis: Excellent code quality detected!")
            print("   No issues found in the API Gateway implementation.")

    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        import traceback

        traceback.print_exc()

    print("=" * 70)
    print("🤖 Ajent X Analysis Complete!")


if __name__ == "__main__":
    main()
