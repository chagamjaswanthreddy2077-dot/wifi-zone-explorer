import csv
import re
import sys

from wifi_stats import summarize_readings


MIN_SIGNAL = -100
MAX_SIGNAL = 0
CSV_HEADER = [f"wifi{number}" for number in range(1, 8)]


def parse_readings(values):
    if len(values) != 7:
        raise ValueError(f"Expected 7 readings, got {len(values)}.")

    readings = []
    for source, value in enumerate(values, start=1):
        value = value.strip()
        if not value:
            raise ValueError(f"Wi-Fi {source} is missing a reading.")
        if re.fullmatch(r"[+-]?[0-9]+", value) is None:
            raise ValueError(f"Wi-Fi {source} must be an integer. Got {value!r}.")
        readings.append(int(value))

    return readings


def validate_readings(readings):
    for source, value in enumerate(readings, start=1):
        if not MIN_SIGNAL <= value <= MAX_SIGNAL:
            raise ValueError(
                f"Wi-Fi {source} must be between {MIN_SIGNAL} and "
                f"{MAX_SIGNAL}. Got {value}."
            )


def rank_readings(readings):
    sources = list(enumerate(readings, start=1))

    # The first match wins ties, so the lowest source number wins.
    strongest = max(sources, key=lambda source: source[1])
    weakest = min(sources, key=lambda source: source[1])
    return strongest, weakest


def process_csv(filename):
    valid_rows = []
    missing_counts = [0] * 7

    with open(filename, encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        header = next(reader, None)

        if header is None:
            raise ValueError("The CSV file is empty.")
        if header != CSV_HEADER:
            raise ValueError(f"The CSV header must be {','.join(CSV_HEADER)}.")

        next_line = 2
        for row in reader:
            line_number = next_line
            next_line = reader.line_num + 1

            for column, value in enumerate(row[:7]):
                if not value.strip():
                    missing_counts[column] += 1

            try:
                readings = parse_readings(row)
                validate_readings(readings)
            except ValueError as error:
                print(f"Line {line_number}: {error}")
                continue

            valid_rows.append(readings)
            (strongest, high), (weakest, low) = rank_readings(readings)
            print(
                f"Line {line_number}: Strongest Wi-Fi {strongest} ({high}), "
                f"weakest Wi-Fi {weakest} ({low})"
            )

        if next_line == 2:
            raise ValueError("The CSV has a header but no data rows.")

    print("\nSignal summary")
    for column, (count, minimum, maximum, mean) in enumerate(
        summarize_readings(valid_rows)
    ):
        if count:
            stats = f"min={minimum}, max={maximum}, mean={mean:.2f}"
        else:
            stats = "min=N/A, max=N/A, mean=N/A"

        print(
            f"Wi-Fi {column + 1}: count={count}, {stats}, "
            f"missing={missing_counts[column]}"
        )


def main(arguments):
    try:
        if arguments and arguments[0] == "--csv":
            if len(arguments) != 2:
                raise ValueError("Usage: python wifi_client.py --csv filename.csv")
            process_csv(arguments[1])
            return 0

        readings = parse_readings(arguments)
        validate_readings(readings)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    (strongest, high), (weakest, low) = rank_readings(readings)
    print(f"Strongest: Wi-Fi {strongest} ({high})")
    print(f"Weakest: Wi-Fi {weakest} ({low})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))