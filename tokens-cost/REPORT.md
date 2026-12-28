# Models, Tokens and Cost

Checked on 28 December 2026.

## 1. Model families
| Family | Owner | Weights | Context window (example model) | Strengths | Source |
|---|---|---|---|---|---|
| GPT | OpenAI | Closed (API). OpenAI also has separate open-weight gpt-oss models | 1.05M (GPT-6.2 Sol) | Range from low-cost to flagship; coding and agents | [1] |
| Claude | Anthropic | Closed | 1M (Sonnet 5.6) | Coding, agent and enterprise work | [2], [3] |
| Llama | Meta | Open weights (Llama 4 Community License) | 10M Scout, 1M Maverick | Self-hosting, long context, text and image input | [4] |
| Gemini | Google | Closed (Gemma is Google's separate open family) | 1,048,576 (3.8 Flash) | Text, image, video, audio and PDF input; agents | [5] |

## 2. Token counts (tiktoken, o200k_base)
| Text | Words | Tokens | Words per token | Fits 8k | Fits 128k |
|---|---|---|---|---|---|
| Sentence | 9 | 10 | 0.90 | Yes | Yes |
| Paragraph | 65 | 72 | 0.90 | Yes | Yes |
| Page | 382 | 427 | 0.89 | Yes | Yes |
| JSON | 18 | 64 | 0.28 | Yes | Yes |
| Tamil sentence | 8 | 22 | 0.36 | Yes | Yes |

- All five texts fit both windows. The largest (427 tokens) uses about 5% of an 8k window.
- JSON and Tamil need far more tokens per word than English. Words are counted by splitting on spaces.
- o200k_base is an OpenAI tokenizer, so Claude, Llama and Gemini counts will differ.

## 3. Cost calculation
`cost = (input_tokens x price_in + output_tokens x price_out) / 1,000,000`

- Input per month: 1,000 chats x 30 days x 1,500 = 45,000,000 tokens
- Output per month: 1,000 chats x 30 days x 400 = 12,000,000 tokens

| Model | Price in / out per 1M (USD) | Monthly cost (USD) | Source |
|---|---|---|---|
| GPT-6 Luna | 0.10 / 0.50 | 10.50 | [1] |
| Claude Haiku 5.5 (prompts up to 100k) | 0.10 / 0.50 | 10.50 | [3] |
| Gemini 3.8 Flash, to 31 Dec 2026 | 0.75 / 3.75 | 78.75 | [6] |
| Gemini 3.8 Flash, from 1 Jan 2027 | 1.50 / 7.50 | 157.50 | [6] |
| GPT-6.2 Sol | 2.00 / 10.00 | 210.00 | [1] |
| Claude Sonnet 5.6 | 2.00 / 10.00 | 210.00 | [2] |

Example: GPT-6 Luna = 45 x 0.10 + 12 x 0.50 = 4.50 + 6.00 = **10.50**.
This assumes 1,500 and 400 tokens for every model and ignores caching and batch discounts.

## 4. Recommendations
**Public customer-support bot: GPT-6 Luna**
1. It is a hosted API, so there are no servers to run.
2. About $10.50 a month for this traffic.
3. OpenAI positions it for focused, high-volume work.
4. Claude Haiku 5.5 has the same price here, so test both on real questions.
5. Add a human hand-over, because either model can answer wrongly.

**Private on-premise tool: Llama 4 Scout**
1. Its weights can be downloaded and run on our own servers.
2. Confidential data need not leave the company.
3. It has a very long context window for large documents.
4. We pay for GPUs and upkeep instead of a price per token.
5. Check the license and test quality on our own documents first.

## Sources
1. https://developers.openai.com/api/docs/models
2. https://platform.claude.com/docs/en/models/sonnet-5-6/overview
3. https://platform.claude.com/docs/en/models/haiku-5-5/overview
4. https://ai.meta.com/blog/llama-4-multimodal-intelligence/
5. https://ai.google.dev/gemini-api/docs/models/gemini-3.8-flash
6. https://aistudio.google.com/docs/models/gemini-3.8-flash (prices; the 2027 rate is as listed by https://www.morphllm.com/gemini-api-pricing, a third party)
