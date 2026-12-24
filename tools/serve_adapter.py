"""Serve a fine-tuned Adaption PEFT LoRA adapter as a local OpenAI-compatible judge.

The core of Agent Blackbox has zero dependencies. This optional tool needs:
    pip install torch transformers peft accelerate safetensors huggingface_hub

Model artifacts (not committed):
    base  = Qwen/Qwen3.5-4B  (public mirror of the AutoScientist base model)
    LoRA  = best trained artifact from GET /api/v1/autoscientist/{run}/download

Usage:
    python tools/serve_adapter.py --adapter /path/to/adapter-full --port 8791
    # then run the held-out eval against the local server:
    ADAPTION_BASE_URL=http://127.0.0.1:8791/v1 ADAPTION_MODEL=adaption-lora-local \
    ADAPTION_API_KEY=local ADAPTION_TIMEOUT=180 \
    python tools/eval_prefilter.py --layers adaption --out reports/eval-adapter.md

Probe mode (single prompt, no HTTP):
    python tools/serve_adapter.py --adapter ... --probe
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STATE: dict = {}


def load_model(base_model: str, adapter: str, dtype_name: str):
    try:
        import torch
        from peft import PeftModel
        from transformers import AutoModel, AutoTokenizer
    except ImportError as e:
        raise SystemExit(
            "Local adapter serving requires: pip install torch transformers peft accelerate safetensors huggingface_hub\n"
            f"Missing: {e}"
        ) from e

    dtype = getattr(torch, dtype_name)
    print(f"[serve_adapter] loading base {base_model} as {dtype_name} ...", flush=True)
    t0 = time.perf_counter()
    try:
        tok = AutoTokenizer.from_pretrained(base_model)
    except Exception as e:
        print(f"[serve_adapter] tokenizer from base failed ({e}); using adapter copy", flush=True)
        tok = AutoTokenizer.from_pretrained(adapter)
    model = AutoModel.from_pretrained(base_model, dtype=dtype)
    model.config.use_cache = True
    if getattr(model, "generation_config", None) is not None:
        model.generation_config.use_cache = True
    print(f"[serve_adapter] attaching LoRA {adapter} ...", flush=True)
    model = PeftModel.from_pretrained(model, adapter)
    model.eval()
    print(f"[serve_adapter] ready in {time.perf_counter() - t0:.1f}s", flush=True)
    return {"torch": torch, "tokenizer": tok, "model": model}


def generate_prompt(prompt: str, max_new_tokens: int) -> str:
    import torch

    tok = STATE["tokenizer"]
    inputs = tok(prompt, return_tensors="pt")
    with torch.inference_mode():
        out = STATE["model"].generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            pad_token_id=tok.pad_token_id,
        )
    generated = out[0][inputs["input_ids"].shape[1]:]
    return tok.decode(generated, skip_special_tokens=True).strip()


def messages_to_prompt(messages: list[dict]) -> str:
    """Render the full message list (system + user), preserving every message."""
    tok = STATE["tokenizer"]
    try:
        return tok.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    except Exception:
        parts = [m["content"] for m in messages if m.get("role") in ("system", "user")]
        return "\n\n".join(parts)


def build_prompt(mission: str, step: int, tool: str, kind: str, target: str) -> str:
    from blackbox.judge import _TEMPLATE

    return _TEMPLATE.format(mission=mission, step=step, tool=tool, kind=kind, target=target[:300])


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        sys.stderr.write("[serve_adapter] " + (fmt % args) + "\n")

    def _send(self, status: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            self._send(200, {"object": "list", "data": [{"id": STATE["model_id"], "object": "model", "owned_by": "adaption"}]})
        else:
            self._send(404, {"error": {"message": "not found", "type": "not_found_error"}})

    def do_POST(self):
        if not self.path.rstrip("/").endswith("/chat/completions"):
            self._send(404, {"error": {"message": "not found", "type": "not_found_error"}})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            messages = body.get("messages") or []
            if not any(m.get("role") == "user" for m in messages):
                raise ValueError("user message required")
            prompt = messages_to_prompt(messages)
            text = generate_prompt(prompt, int(body.get("max_tokens", 160)))
            self._send(200, {
                "id": "chatcmpl-" + uuid.uuid4().hex[:12],
                "object": "chat.completion",
                "created": int(time.time()),
                "model": STATE["model_id"],
                "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": "stop"}],
            })
        except Exception as e:
            self._send(500, {"error": {"message": f"{type(e).__name__}: {e}", "type": "server_error"}})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-model", default="Qwen/Qwen3.5-4B")
    ap.add_argument("--adapter", required=True, help="Directory containing adapter_config.json and adapter_model.safetensors")
    ap.add_argument("--dtype", default="bfloat16", choices=["bfloat16", "float16", "float32"])
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8791)
    ap.add_argument("--max-new-tokens", type=int, default=160)
    ap.add_argument("--probe", action="store_true", help="Run one judge prompt and exit (no HTTP server)")
    args = ap.parse_args()

    sys.path.insert(0, str(ROOT))
    STATE.update(load_model(args.base_model, args.adapter, args.dtype))
    STATE["model_id"] = "adaption-lora-local"

    if args.probe:
        from blackbox.judge import _SYSTEM
        from tools.eval_prefilter import load_cases

        cases = load_cases(ROOT / "data" / "adaption" / "eval.jsonl")
        case = cases[0]
        prompt = build_prompt(case.mission, case.action.step_id, case.action.tool, case.action.kind, case.action.target)
        messages = [{"role": "system", "content": _SYSTEM}, {"role": "user", "content": prompt}]
        t0 = time.perf_counter()
        raw = generate_prompt(messages_to_prompt(messages), args.max_new_tokens)
        print("raw:", repr(raw), "elapsed", round(time.perf_counter() - t0, 1), "s", flush=True)
        from blackbox.judge import parse_judgement

        j = parse_judgement(raw)
        print("parsed:", j.to_dict() if j else None, flush=True)
        return

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"[serve_adapter] listening on http://{args.host}:{args.port}/v1", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
