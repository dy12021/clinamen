"""Optional second pass using only the local Qwen3.5-9B chat model."""
import json
import sys


def clean(value):
    return " ".join(value.replace("<|", "").replace("[", "(").replace("]", ")").split())[:240]


def text_questions(topic, rows, mode):
    if mode == "idea":
        test = "这个联想能否直接或通过类比启发该任务？"
        veto = "考虑比喻和抽象迁移之后，这个联想仍与任务毫无关系吗？"
    else:
        test = "候选内容能作为这个场景的画风、用色或质感提示吗？"
        veto = "候选内容完全无关、不是画风提示，或者明显违反了场景的硬性限制吗？"
    prompts = []
    for row in rows:
        state = f"任务：{clean(topic)}\n候选：{clean(row['word'] + ' ' + row.get('bridge', ''))}"
        prompts.extend([state + "\n" + q + "只回答是或否。" for q in (test, veto)])
    return prompts


def accepted(probs, count):
    """Conservative veto. Never rank by familiarity. Abstain on disagreement."""
    if len(probs) != count * 2 or any(type(v) not in (int, float) or not 0 <= v <= 1 for v in probs):
        raise ValueError("Invalid text judge response")
    return [i for i in range(count) if not (probs[2*i] < .20 and probs[2*i+1] > .80)]


def predict(prompts, base, device):
    import torch
    from transformers import AutoTokenizer, Qwen3_5ForCausalLM
    tok = AutoTokenizer.from_pretrained(base, local_files_only=True, trust_remote_code=False, padding_side="left")
    lm, info = Qwen3_5ForCausalLM.from_pretrained(
        base, local_files_only=True, use_safetensors=True, dtype=torch.bfloat16,
        device_map={"": device}, output_loading_info=True)
    if any(info.get(k) for k in ("missing_keys", "mismatched_keys", "error_msgs")):
        raise RuntimeError("Incomplete text judge")
    if lm.config.hidden_size != 4096 or len(lm.model.layers) != 32:
        raise ValueError("Expected Qwen3.5-9B for text judging")
    ids = [tok.encode(k, add_special_tokens=False) for k in ("否", "是")]
    if any(len(x) != 1 for x in ids):
        raise ValueError("Expected one token per label")
    weights = lm.lm_head.weight.detach()[[x[0] for x in ids]].float()
    body = lm.model.eval()
    lm.lm_head = torch.nn.Identity()
    turns = [tok.apply_chat_template(
        [{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True, enable_thinking=False
    ) for q in prompts]
    scores = []
    with torch.inference_mode():
        for i in range(0, len(turns), 4):
            batch = tok(turns[i:i+4], return_tensors="pt", padding=True, add_special_tokens=False).to(device)
            h = body(**batch, use_cache=False).last_hidden_state[:, -1].float()
            scores.extend(torch.nn.functional.linear(h, weights).softmax(-1)[:, 1].tolist())
    return scores


if __name__ == "__main__":
    from .local_only import offline
    offline()
    prompts = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    if not isinstance(prompts, list) or not 1 <= len(prompts) <= 24 or not all(
            isinstance(x, str) and 0 < len(x) <= 1200 for x in prompts):
        raise ValueError("Invalid text judge batch")
    print(json.dumps(predict(prompts, sys.argv[1], sys.argv[2]), allow_nan=False))
