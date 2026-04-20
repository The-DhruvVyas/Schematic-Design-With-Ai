from numpy import tests

from sentence_transformers import SentenceTransformer
import faiss
import numpy as np
import json

model = SentenceTransformer('all-MiniLM-L6-v2')

with open("data/parsed_designs.json", "r") as f:
    designs = json.load(f)

texts = [
    d["file"] + " " + " ".join([c["value"] for c in d["components"]])
    for d in designs
]

embeddings = model.encode(texts)

index = faiss.IndexFlatL2(len(embeddings[0]))
index.add(np.array(embeddings))


def retrieve_similar(query, k=2):
    q_emb = model.encode([query])
    D, I = index.search(np.array(q_emb), k)
    return [designs[i] for i in I[0]]