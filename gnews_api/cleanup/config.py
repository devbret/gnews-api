import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    input_file: str
    output_file: str
    log_file: str


def load_config() -> Config:
    parser = argparse.ArgumentParser(
        description="Extract human-readable values from GNews .json output."
    )
    parser.add_argument(
        "-i",
        "--input",
        default="gnews_results.json",
        help="Path to input .json",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="gnews_cleaned.txt",
        help="Path to output .txt",
    )
    parser.add_argument(
        "-l",
        "--log",
        default="gnews_cleaned.log",
        help="Path to log file",
    )
    args = parser.parse_args()

    return Config(
        input_file=args.input,
        output_file=args.output,
        log_file=args.log,
    )
