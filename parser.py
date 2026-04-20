import os
import re
import json

RAW_FOLDER = "data/raw"
OUTPUT_FILE = "data/parsed_designs.json"


def parse_kicad_sch(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    components = []
    connections = []

    # Extract components (basic)
    comp_matches = re.findall(r'\(symbol.*?\(property "Reference" "(.*?)"\).*?\(property "Value" "(.*?)"\)', content, re.DOTALL)

    for ref, value in comp_matches:
        components.append({
            "ref": ref,
            "value": value
        })

    # Extract nets (very basic)
    nets = re.findall(r'\(wire .*?\)', content)

    for i, net in enumerate(nets):
        connections.append([f"net_{i}", "unknown"])

    return {
        "file": os.path.basename(file_path),
        "components": components,
        "connections": connections
    }


def run_parser():
    all_designs = []

    for file in os.listdir(RAW_FOLDER):
        if file.endswith(".kicad_sch"):
            path = os.path.join(RAW_FOLDER, file)
            parsed = parse_kicad_sch(path)
            all_designs.append(parsed)

    with open(OUTPUT_FILE, "w") as f:
        json.dump(all_designs, f, indent=2)

    print(f" Parsed {len(all_designs)} designs")


if __name__ == "__main__":
    run_parser()