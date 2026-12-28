# OpenAI vs Anthropic: request and response format

| Item | OpenAI (chat.completions) | Anthropic (messages) |
|---|---|---|
| Method | client.chat.completions.create | client.messages.create |
| System prompt | a message with role "system" (or "developer") | separate `system` parameter |
| Output limit | `max_completion_tokens` (`max_tokens` is deprecated) | `max_tokens`, required |
| Temperature | accepted only by some models or settings | left out here; newer models restrict it |
| Answer text | `response.choices[0].message.content` | text blocks in `response.content` |
| Why it stopped | `choices[0].finish_reason` | `stop_reason` |
| Input tokens | `usage.prompt_tokens` | `usage.input_tokens` |
| Output tokens | `usage.completion_tokens` | `usage.output_tokens` |
| Total tokens | `usage.total_tokens` | not returned; add the two (plus cache tokens if caching is used) |

Note: the OpenAI SDK calls were run against Gemini (gemini-3.5-flash-lite) through its OpenAI-compatible endpoint. ask_claude was not run because no Anthropic API key was available.
