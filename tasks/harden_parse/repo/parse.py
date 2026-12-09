def parse_records(raw):
    return [line.split(",") for line in raw.splitlines()]
