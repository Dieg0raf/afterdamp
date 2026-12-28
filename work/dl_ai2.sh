#!/bin/bash
# larger Wan 2.2 model, detail half only (Apache 2.0), after the first set is in
D=/Users/diegorafael/Movies/afterdamp/work/dl/ai/kijai; cd "$D" || exit 1
until [ -f umt5.safetensors.ok ]; do sleep 5; done
C=https://huggingface.co/Comfy-Org/Wan_2.2_ComfyUI_Repackaged/resolve/main/split_files
g(){ [ -f "$2.ok" ] || { curl -sfL --retry 5 -C - -A "Mozilla/5.0" "$1" -o "$2" && touch "$2.ok"; } ; }
g https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Wan2_1_VAE_fp32.safetensors vae21.safetensors
g $C/loras/wan2.2_t2v_lightx2v_4steps_lora_v1.1_low_noise.safetensors low4.safetensors
g $C/diffusion_models/wan2.2_t2v_low_noise_14B_fp16.safetensors low14.safetensors
ls -la
