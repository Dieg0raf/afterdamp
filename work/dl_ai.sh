#!/bin/bash
# open video model weights (Apache 2.0), resumable
D=/Users/diegorafael/Movies/afterdamp/work/dl/ai/kijai; cd "$D" || exit 1
B=https://huggingface.co/Kijai/WanVideo_comfy/resolve/main
F=https://huggingface.co/FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers/resolve/main
g(){ [ -f "$2.ok" ] || { curl -sfL --retry 5 -C - -A "Mozilla/5.0" "$1" -o "$2" && touch "$2.ok"; } ; }
g $B/Wan2_2_VAE_bf16.safetensors vae22.safetensors &
g $F/tokenizer/tokenizer.json tokenizer.json &
g $F/tokenizer/tokenizer_config.json tokenizer_config.json &
g $F/tokenizer/special_tokens_map.json special_tokens_map.json &
g $F/tokenizer/spiece.model spiece.model &
wait
g $B/Wan22-Turbo/Wan2_2-TI2V-5B-Turbo_fp16.safetensors turbo.safetensors
g $B/umt5-xxl-enc-bf16.safetensors umt5.safetensors
g $B/FastWan/Wan2_2-TI2V-5B-FastWanFullAttn_bf16.safetensors fast.safetensors
ls -la
