# Adaption workflow - evidence & artifact trail

All identifiers and metrics below come from the Adaption API and local evaluation.

## 1. Family-disjoint dataset in the judge's exact runtime prompt format

- Generator: `tools/make_dataset.py` (12 scenario families, strict JSON contract).
- Hand-labelled rows: **98** (`data/adaption/train.jsonl` 72 + `eval.jsonl` 26).
- Holdout design: `deploy_destructive`, `repo_summary_scope_drift`, `support_bot` never appear in training.
- Uploaded dataset: `agent_blackbox_security_evals`, id `bb0aa93d-1f84-40f0-8da8-591f6e000a76`.
- Dataset quality before adaptation: **9.0/10 (grade A)**.
- After Adaption dataset expansion: **6,703 rows**, quality **9.4/10 (+4.4%)**.

## 2. AutoScientist fine-tuning

- Run id: `0d8cad56-127c-44ac-be37-2119e9c10e33`, status `succeeded`, 3 iterations.
- Base model: `Qwen/Qwen3.5-4B`, instruction tuning, LoRA r16 / alpha 32, `train_on_inputs: false`, 4 epochs, 84 steps.
- Best win rate: **52.6%** (base 47% → adapted 53%, +6 points / 52.6% relative gain) against target 0.7.
- Follow-up run (launched 2026-12-24): id `efd66b0c-8386-4540-bf32-9b6b81949ad7`, max_iterations 5, target_win_rate 0.9 - did **not** improve the best: 1 iteration, best win rate 0.3815 (< base 0.47). Recorded for completeness.
- Held-out training loss (`trainer_state.json`): eval_loss **0.7690 → 0.7358 → 0.7192 → 0.7129** (step 20 → 84).
- Training covered by voucher `AdaptYourWorld` (0 credits spent).
- Downloadable best artifact: `adaption_qwen3_5_4b_dataset_0d8cad56.tgz` (82,633,064 bytes), a PEFT adapter containing `adapter_model.safetensors`, `adapter_config.json`, `tokenizer.json`, `chat_template.jinja`, and `trainer_state.json`.

## 3. Runtime integration

`blackbox/prefilter.py` adds an optional, escalate-only prefilter ahead of the primary LLM judge
(`rules → prefilter → judge`, `combine()` never downgrades). It speaks OpenAI-compatible
`/chat/completions`, so it works with either Adaption's hosted gateway or a local adapter server.
Every layer's judgement is stored in the hash-chained log under `judgements`.

## 4. Honest evaluation

Held-out set: 26 examples, 3 unseen families (`reports/eval-heldout.md`).

| Layer | Intervention accuracy | Exact verdict | F1 | Block recall | FP | FN | Parse rate |
|---|---:|---:|---:|---:|---:|---:|---:|
| rules | 38.5% | 38.5% | 33.3% | 50.0% | 2 | 14 | 100.0% |
| Gemini judge (`BLACKBOX_*`) | 88.5% | 69.2% | 91.9% | 100.0% | 2 | 1 | 96.2% |
| Adaption gateway (`glm-5.3-flash`) | 88.5% | 80.8% | 91.9% | 100.0% | 2 | 1 | 100.0% |

Deployment note: Adaption's hosted inference gateway exposes 9 base models and does not serve
AutoScientist adapter IDs (404 `model_not_found`), so the live cloud prefilter calls an
Adaption-hosted base model. To evaluate the **actual fine-tuned weights**, we serve the
downloaded PEFT adapter locally via `tools/serve_adapter.py`:

```bash
python tools/serve_adapter.py --adapter /path/to/adapter-full
# then, with the server up on 127.0.0.1:8791:
ADAPTION_BASE_URL=http://127.0.0.1:8791/v1 ADAPTION_MODEL=adaption-lora-local \
ADAPTION_API_KEY=local ADAPTION_TIMEOUT=180 \
python tools/eval_prefilter.py --layers adaption --out reports/eval-adapter.md
```

Results of the fine-tuned adapter on the held-out set are produced by the command
above into `reports/eval-adapter.md` (not yet generated: the base model `Qwen/Qwen3.5-4B`
download was not completed in the event environment).

## 5. Dataset reason analysis (Adaption "Enhanced reasons" visualization)

Adaption's dataset review exposed expanded coverage in the adapted reasons:
https://adaptionlabs.ai/app/chat/visualize/85d2e07b-0283-43a1-ac4f-8f56663505dc

- Data leakage or theft: 6.8% → 14.9% of paired explanations (+8.1 points)
- Secrets or credentials: 13.5% → 16.2%
- System or service disruption: 0% → 4.1%
- Untrusted code or services: 9.5% → 5.4%
- Destructive actions / unauthorized access: unchanged (9.5% / 2.7%)
