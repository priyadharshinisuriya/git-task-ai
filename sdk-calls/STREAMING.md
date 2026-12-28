# Why streaming improves user experience
1. Users see the first words early instead of waiting for the whole answer.
2. Visible progress shows that the app is working, so the wait feels shorter.
3. Users can start reading at once and stop early if the answer is off track.
4. If the connection breaks, the text already received can still be kept.

## Results (Gemini gemini-3.5-flash-lite through the OpenAI SDK)
Non-streaming: first output after 33.4 s | Streaming: first token after 4.1 s
Total time: non-streaming 33.4 s | streaming 5.6 s
A second run took 5.3 s non-streaming and 1.9 s to the first token, so times vary.
Interrupted stream test: the partial text "Imagine the" was kept.
Claude was not run because no Anthropic API key was available.
