"""What a model's 'thought' looks like: readable words vs the numbers underneath (neuralese, Dec 2026 news).
Run: docker run --rm -v <this dir>:/lab -v voicelab-cache:/root/.cache voicelab-qwen3 python /lab/thought.py
"""
import os, time, warnings
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
warnings.filterwarnings("ignore")
PAUSE = float(os.environ.get("PAUSE", 0))  # recording only: hold each section on screen
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, TextStreamer

MODEL = "Qwen/Qwen2.5-0.5B-Instruct"
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32).eval()

q = "A shop sells pens at 3 dollars each. I buy 4 pens. How much do I pay? Think step by step."
ids = tok.apply_chat_template([{"role": "user", "content": q}], add_generation_prompt=True, return_tensors="pt")
print("=== THE THOUGHT YOU CAN READ ===")
out = model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=80, do_sample=False,
                     streamer=TextStreamer(tok, skip_prompt=True, skip_special_tokens=True))

with torch.no_grad():
    h = model(out, output_hidden_states=True).hidden_states[-1][0]  # [tokens, hidden]
n, gen = ids.shape[1], out[0, ids.shape[1]:]
time.sleep(PAUSE)
print("\n=== THE SAME THOUGHT AS NUMBERS ===")
print("numbers per word piece:", h.shape[-1])
print("word pieces in the thought:", len(gen))
print("numbers in the whole thought:", f"{len(gen) * h.shape[-1]:,}")

v = h[n - 1]  # the vector the model was holding just before its first word
probs = torch.softmax(model.lm_head(v), -1)
top = torch.topk(probs, 5)
time.sleep(PAUSE)
print("\n=== ONE VECTOR, SEVERAL WORDS AT ONCE ===")
for p, i in zip(top.values.tolist(), top.indices.tolist()):
    print(f"{tok.decode([i])!r:>12}  {p*100:5.1f}%")

time.sleep(PAUSE)
print(f"\n=== THAT VECTOR, ALL {h.shape[-1]} NUMBERS ===")
print(" ".join(f"{x:+.2f}" for x in v.tolist()))
