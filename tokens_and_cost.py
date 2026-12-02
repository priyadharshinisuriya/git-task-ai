import json
import tiktoken

enc = tiktoken.get_encoding("cl100k_base")


sentence = "The quick brown fox jumps over the lazy dog."

paragraph = (
    "Artificial intelligence is changing how companies handle everyday work. "
    "Chatbots answer customer questions, tools summarize long documents, and "
    "models help developers write and review code. To use these systems well, "
    "teams need to understand tokens, because tokens decide how much text a "
    "model can read, how much it can write, and how much each request costs."
)


page = (paragraph + " ") * 6

tamil = (
    "செயற்கை நுண்ணறிவு நம் அன்றாட வாழ்க்கையை மாற்றி வருகிறது. "
    "வாடிக்கையாளர் கேள்விகளுக்கு பதில் அளிக்க நிறுவனங்கள் சாட்பாட்களை பயன்படுத்துகின்றன. "
    "இந்த அமைப்புகளை சரியாக பயன்படுத்த டோக்கன்கள் பற்றி தெரிந்து கொள்ள வேண்டும்."
)

json_obj = json.dumps({
    "employee_id": 1024,
    "name": "Priya",
    "department": "Data Engineering",
    "skills": ["Python", "SQL", "Embeddings"],
    "active": True,
    "address": {"city": "Madurai", "state": "Tamil Nadu"},
}, indent=2)

texts = {
    "Sentence": sentence,
    "Paragraph": paragraph,
    "Page": page,
    "Tamil": tamil,
    "JSON": json_obj,
}


print(f"{'Text':<10} {'Words':>6} {'Tokens':>7} {'Words/Token':>12}")
token_counts = {}
for name, text in texts.items():
    tokens = len(enc.encode(text))
    words = len(text.split())
    token_counts[name] = tokens
    print(f"{name:<10} {words:>6} {tokens:>7} {words / tokens:>12.2f}")


def estimate_cost(input_tokens, output_tokens, price_in, price_out):
    return (input_tokens / 1_000_000) * price_in + (output_tokens / 1_000_000) * price_out


PRICE_IN = 0.50   
PRICE_OUT = 1.50   
chats_per_day = 500
days = 30
input_per_chat = 1500
output_per_chat = 400

total_in = chats_per_day * days * input_per_chat
total_out = chats_per_day * days * output_per_chat
monthly = estimate_cost(total_in, total_out, PRICE_IN, PRICE_OUT)

print(f"\nMonthly input tokens : {total_in:,}")
print(f"Monthly output tokens: {total_out:,}")
print(f"Estimated monthly cost: ${monthly:,.2f}")


print("\nContext window fit:")
for name, tokens in token_counts.items():
    print(f"{name:<10} {tokens:>6} tokens | 8k: {'YES' if tokens <= 8192 else 'NO'} | 128k: {'YES' if tokens <= 128000 else 'NO'}")