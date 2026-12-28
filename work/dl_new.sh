#!/bin/zsh
# photoreal picture model (Z-Image Turbo, Apache 2.0) and picture-to-video model (Wan 2.2 I2V A14B, Apache 2.0) with its 4-step add-on (Apache 2.0)
cd /Users/diegorafael/Movies/afterdamp/work
g() { [ -f $2.ok ] || python3 dl_par.py $1 $2 8 || echo FAIL $2; }
for f in text_encoder/0 text_encoder/1 transformer/0 transformer/1 vae/0; do mkdir -p dl/ai/zimg/${f:h}; g https://huggingface.co/filipstrand/Z-Image-Turbo-mflux-4bit/resolve/main/$f.safetensors dl/ai/zimg/$f.safetensors; done
echo ZIMG DONE
g https://huggingface.co/lightx2v/Wan2.2-Lightning/resolve/main/Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1/high_noise_model.safetensors dl/ai/i2v/l_high.safetensors
g https://huggingface.co/lightx2v/Wan2.2-Lightning/resolve/main/Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1/low_noise_model.safetensors dl/ai/i2v/l_low.safetensors
g https://huggingface.co/SceneWorks/wan2.2-i2v-a14b-mlx/resolve/main/q4/high_noise_model.safetensors dl/ai/i2v/high.safetensors
g https://huggingface.co/SceneWorks/wan2.2-i2v-a14b-mlx/resolve/main/q4/low_noise_model.safetensors dl/ai/i2v/low.safetensors
echo ALL DONE
