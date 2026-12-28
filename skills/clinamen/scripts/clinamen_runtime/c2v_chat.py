"""Instruction profile for the existing local text backbone. No thinking tokens in supervision."""
from . import c2v_spec
VERSION='clinamen-code2video-2c'
SOURCES=('c2v_prompt.py','c2v_spec.py')
def make_prompt(**row):
    return '<|im_start|>user\n'+c2v_spec.make_prompt(**row).rstrip()+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
def encode(row,tokenizer):
    prompt=make_prompt(**row)
    canonical=tokenizer.apply_chat_template([dict(role='user',content=c2v_spec.make_prompt(**row).rstrip())],
                                tokenize=False,add_generation_prompt=True,enable_thinking=False)
    assert canonical==prompt
    return c2v_spec.encode_answer(row,tokenizer,prompt)
