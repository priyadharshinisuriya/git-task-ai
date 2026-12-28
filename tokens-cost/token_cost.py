"""Token counts, context window check and monthly cost. Run: python token_cost.py"""
import tiktoken

TEXTS = {
    "Sentence": "The quick brown fox jumps over the lazy dog.",
    "Paragraph": (
        "A foundation model is a large model trained on a very broad set of data so that it "
        "can be adapted to many different tasks. Instead of building one model for translation "
        "and another for summarising, a team can use the same model and simply change the "
        "instructions. This saves time, but the model can still give wrong answers, so people "
        "should check important results."
    ),
}
# A "page" here is five different paragraphs, about 380 words in total.
TEXTS["Page"] = "\n\n".join([
    TEXTS["Paragraph"],
    "Tokens are the small pieces of text that a language model reads and writes. A short, "
    "common word is often a single token, while a long or rare word may be split into several. "
    "Punctuation and spaces also affect the count. Providers charge for input tokens and output "
    "tokens separately, and output tokens usually cost more. Counting tokens before sending a "
    "request helps a team predict the bill, stay within limits and decide whether a long "
    "document must be shortened or divided into smaller parts first.",
    "The context window is the largest amount of text a model can consider at one time. It holds "
    "the instructions, the conversation so far, any documents that were attached and the reply "
    "being written. If the total is larger than the window, the request fails or older content "
    "has to be removed. A bigger window is useful for long reports and large code bases, but "
    "filling it costs more money and does not guarantee that every detail will be used well.",
    "Choosing a model is a matter of balancing quality, speed, price and privacy. A public chat "
    "service may prefer a small hosted model because it answers quickly and costs little for each "
    "conversation. A company with confidential records may prefer an open weight model on its own "
    "servers, so that the data never leaves the building. The team then has to buy hardware, apply "
    "updates and watch the system itself, which is extra work.",
    "Before launching any assistant, the team should test it with real questions from users, "
    "including unclear and unfriendly ones. They should measure how often the answers are correct, "
    "how long people wait and what each conversation costs. Sensitive topics need a route to a "
    "human being. Logs help to find problems, although personal details should not be stored "
    "without a good reason. Regular review keeps the service useful as products, prices and "
    "policies change over time.",
])
TEXTS["JSON"] = ('{"customer_id": 1042, "name": "Asha Kumar", "plan": "premium", "active": true, '
                 '"orders": [{"id": "A-17", "total": 1299.50}, {"id": "A-18", "total": 449.00}]}')
TEXTS["Tamil sentence"] = "இன்று வானிலை மிகவும் நன்றாக உள்ளது, நாங்கள் பூங்காவிற்கு செல்கிறோம்."


def estimate_cost(input_tokens, output_tokens, price_in, price_out):
    """Cost in USD. Prices are per 1 million tokens."""
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


# USD per 1M tokens (input, output), standard tier, checked 28 Dec 2026
PRICES = {
    "GPT-6 Luna": (0.10, 0.50),
    "Claude Haiku 5.5": (0.10, 0.50),
    "Gemini 3.8 Flash (to 31 Dec 2026)": (0.75, 3.75),
    "Gemini 3.8 Flash (from 1 Jan 2027)": (1.50, 7.50),
    "GPT-6.2 Sol": (2.00, 10.00),
    "Claude Sonnet 5.6": (2.00, 10.00),
}


def main():
    enc = tiktoken.get_encoding("o200k_base")
    print(f"{'Text':<16}{'Words':>6}{'Tokens':>8}{'Words/token':>13}{'8k':>6}{'128k':>6}")
    for name, text in TEXTS.items():
        words, tokens = len(text.split()), len(enc.encode(text))
        fits = ["Yes" if tokens <= limit else "No" for limit in (8_000, 128_000)]
        print(f"{name:<16}{words:>6}{tokens:>8}{words / tokens:>13.2f}{fits[0]:>6}{fits[1]:>6}")

    tokens_in = 1000 * 30 * 1500
    tokens_out = 1000 * 30 * 400
    print(f"\nPer month (30 days): {tokens_in:,} input and {tokens_out:,} output tokens")
    for model, (price_in, price_out) in PRICES.items():
        print(f"{model:<36}${estimate_cost(tokens_in, tokens_out, price_in, price_out):,.2f}")


if __name__ == "__main__":
    main()
