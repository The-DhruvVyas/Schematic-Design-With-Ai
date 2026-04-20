from ollama_client import generate_circuit
from rag import retrieve_similar
from kicad_gen import generate_netlist


def generate_with_context(user_query):
    context = retrieve_similar(user_query)
    context_text = ""

    for d in context:
        comps = ", ".join([c["value"] for c in d["components"]])
        context_text += f"Design: {d['file']} | Components: {comps}\n"

    prompt = f"""
Previous designs:
{context_text}

Now design:
{user_query}
"""

    return generate_circuit(prompt)


def run_pipeline():
    user_input = input("Enter circuit: ")

    result = generate_with_context(user_input)

    if result is None:
        print("❌ Failed to generate circuit")
        return

    print("\n✅ Generated JSON:\n", result)

    generate_netlist(result)


if __name__ == "__main__":
    run_pipeline()