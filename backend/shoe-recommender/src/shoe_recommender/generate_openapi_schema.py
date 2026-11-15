import json
from pathlib import Path
from shoe_recommender.main import app
import os

OUTPUT_FILE = Path(__file__).resolve().parents[4] / "frontend" / "shoe-recommender" / "openapi.json"

def generate_openapi_schema(output_file):
    schema = app.openapi()
    output_path = Path(output_file)
    output_path.write_text(json.dumps(schema, indent=2))
    print(f"OpenAPI schema saved to {output_file}")

if __name__ == "__main__":
    generate_openapi_schema(OUTPUT_FILE)