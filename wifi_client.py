import csv
import re
import sys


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

    # max() and min() keep the first match, so the lower source number wins ties.
    strongest = max(sources, key=lambda source: source[1])
    weakest = min(sources, key=lambda source: source[1])
    return strongest, weakest


def process_csv(filename):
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

            try:
                readings = parse_readings(row)
                validate_readings(readings)
            except ValueError as error:
                print(f"Line {line_number}: {error}")
                continue

            (strongest, high), (weakest, low) = rank_readings(readings)
            print(
                f"Line {line_number}: Strongest Wi-Fi {strongest} ({high}), "
                f"weakest Wi-Fi {weakest} ({low})"
            )

        if next_line == 2:
            raise ValueError("The CSV has a header but no data rows.")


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