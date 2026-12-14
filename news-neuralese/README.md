# News: Neuralese (Dec 2026)

What an AI "thought" looks like: the readable chain of thought, then the same thought as the numbers the model really works with.
Runs a small open model (Qwen2.5-0.5B-Instruct, about 1 GB download) on CPU. No GPU needed.

```
pip install torch transformers
python thought.py
```

You get:
1. The reasoning as text (streamed).
2. How many numbers sit under it: 896 per word piece, 80 word pieces = 71,680 numbers.
3. One vector "holding" several possible next words at once (71.2% "To", 13.7% "Certainly", ...).
4. That whole vector, all 896 numbers. That is the kind of signal people mean by "neuralese".

`PAUSE=2.5 python thought.py` holds each section on screen (used for the recording). Our output: MEASURED.txt.

Background: Microsoft's Brad Smith, "AI safety can't wait" (Dec 8 2026), and Coconut, "Training Large Language Models to Reason in a Continuous Latent Space" (arXiv 2412.06769).
