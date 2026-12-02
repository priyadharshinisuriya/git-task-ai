import re
import numpy as np
from sentence_transformers import SentenceTransformer


faqs = [
    "How do I reset my account password?",             # IT
    "How do I connect to the company VPN?",            # IT
    "How do I request a new laptop or software?",      # IT
    "What is the leave policy for employees?",         # HR
    "What is the remote work and WFH policy?",         # HR
    "How do I apply for casual leave?",                # HR
    "When is the monthly salary credited to my bank?", # Payroll
    "How can I download my payslip?",                  # Payroll
    "How do I update my bank account details?",        # Payroll
    "How is income tax deducted from my salary?",      # Payroll
]

model = SentenceTransformer("all-MiniLM-L6-v2")
faq_embeddings = model.encode(faqs)

def cosine_similarity(a, b):
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

# 2. Semantic search
def semantic_search(query, top_k=3):
    q = model.encode(query)
    scores = [cosine_similarity(q, e) for e in faq_embeddings]
    top = np.argsort(scores)[::-1][:top_k]
    return [(faqs[i], round(float(scores[i]), 3)) for i in top]


STOPWORDS = {"i", "a", "an", "the", "is", "do", "how", "my", "to", "of",
             "for", "can", "what", "when", "or", "and", "in", "on"}

def tokenize(text):
    return {w for w in re.findall(r"[a-z]+", text.lower()) if w not in STOPWORDS}

def keyword_search(query):
    q_words = tokenize(query)
    results = []
    for faq in faqs:
        overlap = q_words & tokenize(faq)
        if overlap:
            results.append((faq, len(overlap), sorted(overlap)))
    results.sort(key=lambda x: x[1], reverse=True)
    return results[:3] if results else "No match"


queries = ["I cannot log in", "salary credit date", "work from home rules"]

for q in queries:
    print("=" * 70)
    print("QUERY:", q)
    print("\nKeyword:")
    res = keyword_search(q)
    if res == "No match":
        print("  No match")
    else:
        for faq, count, words in res:
            print(f"  {faq}  (matched: {words})")
    print("\nSemantic:")
    for faq, score in semantic_search(q):
        print(f"  {faq}  ({score})")

        from sklearn.decomposition import PCA
import matplotlib.pyplot as plt

pca = PCA(n_components=2)
points = pca.fit_transform(faq_embeddings)

colors = ["tab:blue"] * 3 + ["tab:green"] * 3 + ["tab:red"] * 4  # IT, HR, Payroll
plt.figure(figsize=(10, 7))
plt.scatter(points[:, 0], points[:, 1], c=colors, s=80)
for i, (x, y) in enumerate(points):
    plt.annotate(str(i + 1), (x, y), xytext=(5, 5), textcoords="offset points")
plt.title("FAQ embeddings reduced to 2D (blue=IT, green=HR, red=Payroll)")
plt.savefig("faq_clusters.png", dpi=150)
plt.show()
