def detect_error(log_line):
    """Classify a log line using simple, transparent keyword rules."""
    upper = log_line.upper()
    for keyword, label in (
        ("CRITICAL", "Critical"),
        ("FATAL", "Critical"),
        ("ERROR", "Error"),
        ("WARNING", "Warning"),
        ("WARN", "Warning"),
        ("INFO", "Information"),
        ("DEBUG", "Debug"),
    ):
        if keyword in upper:
            return label
    return "Unknown"
