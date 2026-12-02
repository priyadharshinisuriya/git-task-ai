

| Text | Words | Tokens | Words/Token |
|------|-------|--------|-------------|
| Sentence | 9 | 10 | 0.90 |
| Paragraph | 56 | 67 | 0.84 |
| Page | 336 | 398 | 0.84 |
| Tamil | 23 | 292 | 0.08 |
| JSON | 25 | 77 | 0.32 |


- Holds roughly for English: 0.84 to 0.90 here, because the text uses short common words.
- Does not hold for Tamil (0.08) or JSON (0.32). Tamil script and JSON symbols split into many tokens, so they cost more per word.

- 500 chats/day x 30 days = 15,000 chats
- Input: 22,500,000 tokens, output: 6,000,000 tokens
- Example prices: $0.50 per 1M input, $1.50 per 1M output
- Estimated monthly cost: $20.25
- Prices are examples, so the real cost depends on the model used.


All five texts fit in both an 8k and a 128k window (largest: Page, 398 tokens).
For a real chat, the window must hold the input and the model's reply together.