import numpy as np
from sentence_transformers import SentenceTransformer

sentences = [
    "How do I reset my password?",
    "I forgot my login credentials",
    "What is the leave policy?",
    "How many casual leaves do I get?",
    "The weather in Chennai is hot",
    "Office timings are 9 to 6",
]

model = SentenceTransformer("all-MiniLM-L6-v2")
embeddings = model.encode(sentences)

print("Embedding shape:", embeddings[0].shape)

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

n = len(sentences)
sim = np.zeros((n, n))
for i in range(n):
    for j in range(n):
        sim[i][j] = cosine_similarity(embeddings[i], embeddings[j])

np.set_printoptions(precision=2, suppress=True)
print("\nSimilarity matrix:\n", sim)

pairs = [(sim[i][j], i, j) for i in range(n) for j in range(i + 1, n)]
pairs.sort(reverse=True)

print("\nMost similar pairs:")
for rank, (score, i, j) in enumerate(pairs[:3], start=1):
    print(f"{rank}. {sentences[i]} <-> {sentences[j]}  ({score:.2f})")
