from analyzer.ai_analyzer import analyze_with_ai

print("Starting TechAssist AI...", flush=True)

sample = """
ERROR: Database connection failed.
Connection timeout after 30 seconds.
"""

result = analyze_with_ai(sample)

print("\n========== AI ANALYSIS ==========")
print(result)
print("================================")