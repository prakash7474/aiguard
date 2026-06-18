from ai.risk_analyzer import analyze

print(
    analyze(
        "poisoned-coder",
        "read_file",
        ".env",
        "nodejs"
    )
)
