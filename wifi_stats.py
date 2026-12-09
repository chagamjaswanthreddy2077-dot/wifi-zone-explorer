def summarize_readings(valid_rows):
    summary = []

    for column in range(7):
        values = [row[column] for row in valid_rows]
        count = len(values)
        minimum = min(values, default=None)
        maximum = max(values, default=None)
        mean = sum(values) / count if count else None
        summary.append((count, minimum, maximum, mean))

    return summary