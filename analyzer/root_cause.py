def analyze_error(log_line):
    """Return rule-based hypotheses; these are not guaranteed diagnoses."""
    text = log_line.lower()
    rules = [
        (("database connection failed", "could not connect to database"),
         "Database connection failure",
         "The database may be unavailable or connection settings may be incorrect.",
         "Check database availability, host, port, credentials and network access."),
        (("connection timeout", "timed out"),
         "Connection timeout",
         "A service did not respond within the expected time.",
         "Check network connectivity, service health and timeout configuration."),
        (("authentication failed", "invalid credentials", "unauthorized"),
         "Authentication failure",
         "Credentials, token validity or authentication configuration may be incorrect.",
         "Verify credentials and token expiry; never expose secrets in logs."),
        (("database server unavailable", "service unavailable"),
         "Service unavailable",
         "The dependent service may be stopped, overloaded or unreachable.",
         "Check service health, dependencies and recent deployment changes."),
        (("out of memory", "memory usage"),
         "Memory pressure",
         "The process may be approaching or exceeding its memory limit.",
         "Inspect memory metrics, recent workload changes and possible memory leaks."),
    ]
    for phrases, problem, cause, solution in rules:
        if any(phrase in text for phrase in phrases):
            return {"problem": problem, "cause": cause, "solution": solution}
    return {
        "problem": "Unclassified error",
        "cause": "The rule-based analyzer does not have enough information to identify a likely cause.",
        "solution": "Inspect surrounding log lines, timestamps, configuration and service metrics."
    }
