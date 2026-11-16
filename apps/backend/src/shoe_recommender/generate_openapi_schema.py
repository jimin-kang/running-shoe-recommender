import argparse
import json
from pathlib import Path

from shoe_recommender.main import app


def generate_openapi_schema(output_path: Path):
    schema = app.openapi()
    output_path = Path(output_path)
    output_path.write_text(json.dumps(schema, indent=2))
    print(f"OpenAPI schema saved to {output_path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate the OpenAPI schema.")
    parser.add_argument("output_path", type=Path, help="Path to write the OpenAPI JSON file.")
    args = parser.parse_args()
    generate_openapi_schema(args.output_path)