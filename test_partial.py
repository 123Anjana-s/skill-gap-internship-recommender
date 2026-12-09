from matching import calculate_match

result = calculate_match(["MySQL", "React"], ["SQL", "JavaScript", "Python"])
print("Score:", result["score"])
print("Matched:", result["matched"])
print("Missing:", result["missing"])
print("Partial:", result["partial"])