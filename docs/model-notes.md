# Model notes

Verified profiles for the supported model families. LazyComfy ships one workflow template per model per mode (see `workflow-notes.md`); the parameter defaults below are what those templates use.

Quick reference:

| Model | CLIPLoader type | Steps | CFG | Sampler/Scheduler | Negative | Extra files |
| --- | --- | --- | --- | --- | --- | --- |
| Z Image Turbo | `lumina2` | 8 | 1.0 | res_multistep / simple | ignored (ConditioningZeroOut) | ModelSamplingAuraFlow shift 3; Z-Image-specific LoRAs |
| Krea 2 Turbo | `krea2` | 8 | 1.0 | euler / simple | ignored (ConditioningZeroOut) | Krea LoRAs (`krea2_*`), ComfyUI >= 0.26.0 |
| Flux 3 Klein | `flux3` (NOT `flux2`, NOT DualCLIPLoader) | 16 | 1.0 | euler / simple (official T2I: 15 steps er_sde) | ignored (empty encode / ConditioningZeroOut) | Up to 10 reference images; prompt upsampler file for Enhance |
| Ideogram 4.6 | `ideogram4` | 12 | none (BasicGuider) | euler (Ideogram4Scheduler: mu 1.25 / std 2.25 / alpha 0.25) | none | Optional magic-prompt text-encoder LoRA; no second diffusion model |
| Qwen Image 2.1 | `qwen_image` (TextEncodeQwenImage21) | 25 | 1.0 | euler / simple | supported | Up to 10 reference images, RGBA VAE; edit uses QwenImage21Cache + EmptyLatentImage canvases |
| Qwen Image 2.1 Turbo | `qwen_image` (TextEncodeQwenImage21) | 8 (edit: 8-step ManualSigmas curve) | 1.0 | T2I: euler / simple; edit: euler + ManualSigmas | supported | Official 8-step distilled checkpoint (2026-10-09); same encoder/VAE as 2.1 |
| MOSS Image | `moss_image` | 25 / 30 (edit) | 2.5 / 4.0 (edit) | er_sde / simple; edit: euler / normal | supported (empty T2I, recommended line for edit) | SFT int8 + Qwen 3.5 9B W4A8 + small Flux2 VAE; edit requires the rank-64 edit LoRA; Base and other precisions pickable in the Files menu |
| FIBO Image 2.0 | `fibo2` | 30 / 50 (edit) | 5.0 | euler / simple | supported (Dev edit keeps Bria's VGL negative unless overridden) | `TextEncodeFibo2`; up to 10 references; Qwen3-VL 4B; FLUX.2 VAE; CC BY-NC 4.0 |
| FIBO Image 2.0 Edit Turbo | `fibo2` | 4 | 1.0 | euler / simple | unused at CFG 1 | Same encoder/VAE as Dev; edit-only; CC BY-NC 4.0 |
| MiniMax H3 Image | `minimax` | 6 | 1.0 | euler / simple | ignored (CFG 1, ConditioningZeroOut) | `MiniMaxH3ImageConditioning`; up to 10 references via `<Picture 1>`, …; W4A8 DiT + Qwen3-VL 32B NVFP4 or W4A8 encoder + image VAE; ComfyUI ≥ 0.45.0 |

---

## 1. Z Image Turbo

### Profile at a glance

| Field | Value |
| --- | --- |
| Official name | Tongyi-MAI Z-Image-Turbo |
| Developer | Tongyi-MAI |
| Architecture | 6B S3-DiT, 8-step distilled |
| ComfyUI loader nodes | UNETLoader + CLIPLoader (type `lumina2`) + VAELoader |
| CLIP type | `lumina2` |
| Steps | 8 |
| CFG | 1.0 |
| Sampler/Scheduler | res_multistep / simple |
| Resolution | native 1024x1024 (1216x832 on low-VRAM) |
| Negative prompt | ignored — conditioning is zeroed out |
| img2img support | not supported — text-to-image only |
| Special constraints | bilingual (EN/CN); BF16 needs >= 16 GB VRAM; wrong CLIP type breaks encoding |

### Required files

| ComfyUI dir | File | Size | Source |
| --- | --- | --- | --- |
| `models/diffusion_models/` | `z_image_turbo_bf16.safetensors` | 12.3 GB | `Comfy-Org/z_image_turbo/split_files/diffusion_models/` (fp8/int8 alternates available) |
| `models/text_encoders/` | `qwen_3_4b.safetensors` | 8.04 GB | `Comfy-Org/z_image_turbo/split_files/text_encoders/` |
| `models/vae/` | `ae.safetensors` | 335 MB | `Comfy-Org/z_image_turbo/split_files/vae/` |

### Prompt format

Natural-language prompts; works in English and Chinese (bilingual).

### Negative prompt handling

Ignored. The template zeroes the conditioning with `ConditioningZeroOut`, so the negative field is hidden in the UI for this model.

### Sampling guidance

- 8 steps, cfg 1.0, res_multistep / simple, with `ModelSamplingAuraFlow` shift = 3 chained to the model.
- Native resolution 1024x1024; use 1216x832 to save VRAM.
- BF16 weights need >= 16 GB VRAM — use the fp8/int8 files if you have less.

### ComfyUI notes

- CLIPLoader type must be `lumina2` — anything else produces broken conditioning.
- LoRAs for this model are Z-Image-specific; Flux/SDXL LoRAs do not apply.

---

## 2. Krea 2 Turbo

### Profile at a glance

| Field | Value |
| --- | --- |
| Official name | Krea 2 Turbo v1.0 |
| Developer | Krea AI |
| Architecture | 12B dense DiT, flow matching, 8-step distilled |
| ComfyUI loader nodes | UNETLoader + CLIPLoader (type `krea2`) + VAELoader |
| CLIP type | `krea2` |
| Steps | 8 |
| CFG | 1.0 (disabled) |
| Sampler/Scheduler | euler / simple |
| Resolution | 1K–2K supported |
| Negative prompt | ignored — conditioning is zeroed out |
| img2img support | yes, via VAEEncode + denoise (classic denoise sampling) |
| Special constraints | Qwen3-VL-4B text encoder, Qwen Image VAE; CFG disabled by design; needs ComfyUI >= 0.26.0 |

### Required files

| ComfyUI dir | File | Size | Source |
| --- | --- | --- | --- |
| `models/diffusion_models/` | `krea2_turbo_fp8_scaled.safetensors` | ~13 GB (recommended) | `Comfy-Org/Krea-2/diffusion_models/` (bf16 26.3 GB / int8 alternates) |
| `models/text_encoders/` | `qwen3vl_4b_fp8_scaled.safetensors` | ~4 GB | `Comfy-Org/Krea-2/text_encoders/` |
| `models/vae/` | `qwen_image_vae.safetensors` | ~1 GB | `Comfy-Org/Krea-2/vae/` |

### Prompt format

Natural-language prompts.

### Negative prompt handling

Ignored — the template zeroes the conditioning with `ConditioningZeroOut`.

### Sampling guidance

Plain `KSampler` with euler / simple, 8 steps, cfg 1.0. CFG is disabled for this model by design. Resolutions from 1K up to 2K work.

### img2img notes

VAEEncode + denoise in a standard KSampler chain. Denoise control works (lower = closer to source). There is no official Krea i2i template — LazyComfy uses classic denoise sampling, which behaves predictably.

### ComfyUI notes

- Requires ComfyUI >= 0.26.0.
- Krea LoRAs exist (`krea2_*` in `Comfy-Org/Krea-2/loras/`); they are Krea-specific and not compatible with Flux/SDXL.

---

## 3. Flux 3 Klein

### Profile at a glance

| Field | Value |
| --- | --- |
| Official name | BFL FLUX.3 Image Klein (distilled) |
| Developer | Black Forest Labs (BFL) |
| Architecture | 5.6B flow-matching DiT, distilled (16-step, no guidance) |
| ComfyUI loader nodes | UNETLoader + CLIPLoader (type `flux3`) + VAELoader |
| CLIP type | `flux3` (NOT `flux2`, NOT DualCLIPLoader) |
| Steps | 16 (distilled); official T2I template uses 15 steps er_sde, edit uses 16 steps euler |
| CFG | 1.0 |
| Sampler/Scheduler | euler / simple (T2I default); er_sde optional |
| Resolution | standard latent sizes via EmptyFlux2LatentImage (same /16 128ch format) |
| Negative prompt | ignored — empty encode (T2I) / zeroed conditioning (edit) |
| img2img support | yes, up to 10 reference images via ReferenceMultiLatent (`images.image0`..`image9`, resize ~1 MP); name them image 1 … image 10 in the prompt |
| Prompt upsampler | `qwen3.5_9b_flux3_prompt_upsampler_int8_convrot.safetensors` via TextGenerate (max 3584), same file for T2I and edit |
| Special constraints | Qwen3-VL-4B-Instruct text encoder, Flux2 VAE; repo is gated (FLUX Kommunity license) |

### Required files

| ComfyUI dir | File | Size | Source |
| --- | --- | --- | --- |
| `models/diffusion_models/` | `flux3_image_klein_sd_int8_convrot.safetensors` | 5.8 GB | gated `black-forest-labs/flux-3-image-klein-comfy/diffusion_models/` (alt: `_sd_bf16` 11.1 GB, `_sd_nvfp4` 5.3 GB Blackwell-only) |
| `models/text_encoders/` | `qwen3vl_4b_int8_convrot.safetensors` | 4.9 GB | same repo `text_encoders/` (alt: `_bf16` 8.9 GB) |
| `models/text_encoders/` | `qwen3.5_9b_flux3_prompt_upsampler_int8_convrot.safetensors` | 9.8 GB | same repo `text_encoders/` — Enhance toggle only |
| `models/vae/` | `flux2-vae.safetensors` | 336 MB | same repo `vae/` (same file as Ideogram 4.6) |

### Prompt format

Natural-language prompts.

### Negative prompt handling

Ignored — zeroed with `ConditioningZeroOut` in the T2I template.

### Sampling guidance

- Text-to-image uses the official chain: `Flux2Scheduler` + `CFGGuider` + `KSamplerSelect` (euler) + `RandomNoise` + `SamplerCustomAdvanced`, 4 steps, cfg 1.0.
- Distilled variant overcooks above ~6 steps — keep 4.
- A base (undistilled) variant exists and uses 20 steps, cfg 5, if you prefer.

### img2img notes

LazyComfy's i2i template uses a standard KSampler with denoise for strength control. Full edit workflows (e.g. reference-image conditioning with `ReferenceLatent`) belong in the main ComfyUI editor, not here.

### ComfyUI notes

- Loader type must be `flux2` on a single CLIPLoader — neither `flux` nor `DualCLIPLoader` is correct.
- Flux2 VAE has 32x compression; don't reuse the FLUX.1 `ae.safetensors`.

---

## 4. Ideogram 4.6

### Profile at a glance

| Field | Value |
| --- | --- |
| Official name | Ideogram 4.6 dev (open weights) |
| Developer | Ideogram |
| Architecture | 9.3B single-stream flow-matching DiT; Qwen3-VL-8B-Instruct encoder; VAE-encoded reference tokens |
| ComfyUI loader nodes | UNETLoader + CLIPLoader (type `ideogram4`) + VAELoader |
| CLIP type | `ideogram4` |
| Steps | 12 (`V4_6_TURBO_12`) |
| CFG | none; `BasicGuider`, one transformer pass per step |
| Sampler/Scheduler | euler via `Ideogram4Scheduler`; mu 1.25, std 2.25, alpha 0.25 |
| Resolution | multiples of 16, minimum 256; up to 4096 per side; aspect up to 6:1 |
| Negative prompt | none; only the positive prompt is used |
| img2img support | source image + up to 4 references; output keeps source dimensions; `Ideogram46Snapback`; one edit per run |
| Special constraints | Flux2 VAE; ComfyUI >= 0.48.0; gated HF repo; Ideogram 4.6 Non-Commercial license |

### Required files

| ComfyUI dir | File | Size | Source |
| --- | --- | --- | --- |
| `models/diffusion_models/` | `ideogram_4.6_int8_convrot.safetensors` | 8.9 GB | gated `ideogram-ai/Ideogram-4.6-dev-Comfy/diffusion_models/` (bf16 alternate) |
| `models/text_encoders/` | `qwen3vl_8b_int8_convrot.safetensors` | 8.7 GB | `Comfy-Org/Qwen3-VL/text_encoders/` (bf16 alternate) |
| `models/vae/` | `flux2-vae.safetensors` | 336 MB | `Comfy-Org/flux2-dev/split_files/vae/` |
| `models/loras/` | `qwen3vl_8b_ideogram_4.6_magic_prompt_lora_bf16.safetensors` | 0.8 GB | gated `ideogram-ai/Ideogram-4.6-dev-Comfy/loras/`; Enhance prompt only |

### Prompt format

Plain natural-language prompts work. Structured JSON captions give layout, spelling, color and element control; magic prompt can expand a short brief into the caption Ideogram 4.6 expects. Switch magic prompt off for literal copy, hex codes or JSON captions you wrote yourself.

Prompting notes:

- Put words that should appear in quotes and say where they sit.
- Prefer hex color codes over color names.
- Two to four huge words over a short standfirst is a strong layout shape.
- Describe the change, not the whole picture, for edit-style captions generated by magic prompt in native ComfyUI; say what must not move.

### Negative prompt handling

No negative prompt anywhere; the field is hidden in the UI. Sampling is CFG-free (`guidance_scale` 1.0 in the equivalent pipeline).

### Sampling guidance

Text-to-image chain: `Ideogram4Scheduler` (steps, width, height, mu, std, alpha) + `BasicGuider` + `KSamplerSelect` (euler) + `RandomNoise` + `SamplerCustomAdvanced` + `EmptyFlux2LatentImage`.

Official 4.6 profile:

| Profile | Steps | mu | std | alpha |
| --- | --- | --- | --- | --- |
| V4_6_TURBO_12 | 12 | 1.25 | 2.25 | 0.25 |

### Magic prompt

`Enhance prompt` adds `LoraLoader` + `Ideogram46MagicPrompt`. The LoRA applies only to the base Qwen3-VL-8B text encoder for prompt rewriting (`strength_model` 0, `strength_clip` 1); `CLIPTextEncode` reads the original prompt or generated caption with the unmodified CLIP. No second base text encoder or extra diffusion checkpoint is needed. The adapter is a small LoRA, not a replacement Qwen3-VL-8B model.

For native reference-image magic prompt / edit instructions, wire reference images to `Ideogram46MagicPrompt` in the same order as the reference-latent chain; encode with CLIP without the LoRA.

### ComfyUI notes

- Gated release: accept the Hugging Face terms before downloading.
- Open-weight release with usage restrictions; check the Ideogram 4.6 Non-Commercial license before commercial use.
- If outputs are blocked by safety filters, rephrase the prompt; structured captions often trigger fewer false positives.

---

## 5. Qwen Image 2.1 Turbo

### Profile at a glance

| Field | Value |
| --- | --- |
| Official name | Qwen-Image-2.1-Turbo |
| Developer | Alibaba Qwen |
| Architecture | 7B DiT turbo-distilled, 8-step |
| ComfyUI loader nodes | UNETLoader + CLIPLoader (type `qwen_image`) + VAELoader |
| CLIP type | `qwen_image` |
| Steps | 8 |
| CFG | 1.0 |
| Sampler/Scheduler | T2I: euler / simple; edit: KSamplerSelect euler + fixed ManualSigmas curve |
| Resolution | native 2K presets, same as base 2.1; edits default to 1024×1280 |
| Negative prompt | supported (TextEncodeQwenImage21 `negative_prompt`) |
| img2img support | yes, up to 10 reference images via TextEncodeQwenImage21 + QwenImage21Cache |
| Special constraints | same text encoder and VAE as Qwen Image 2.1 — only the transformer is new |

### Required files

| ComfyUI dir | File | Size | Source |
| --- | --- | --- | --- |
| `models/diffusion_models/` | `qwen_image_2.1_turbo_int8_convrot.safetensors` | 7.26 GB | `Comfy-Org/Qwen-Image-2.1/diffusion_models/` |
| `models/text_encoders/` | `qwen3vl_8b_int8_convrot.safetensors` | ~9.35 GB | `Comfy-Org/Qwen-Image-2.1/text_encoders/` (shared with base 2.1) |
| `models/vae/` | `qwen_image_2.1_vae_bf16.safetensors` | 676 MB | `Comfy-Org/Qwen-Image-2.1/vae/` (shared with base 2.1) |

Alternates in the same repo: `qwen_image_2.1_turbo_bf16.safetensors` (14.23 GB full precision) and the `qwen_image_2.1_turbo_lora_avg_rank_178_bf16.safetensors` LoRA (913 MB) — load the LoRA on top of the base transformer instead of swapping checkpoints.

### Sampling guidance

- T2I: 8 steps, cfg 1.0, euler / simple.
- Edit: the official 8-step schedule (`1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0`) runs through `CFGGuider` + `SamplerCustomAdvanced`. Requesting a different step count resamples that curve; the Scheduler picker is unused in the edit graph.
- Same resolution presets as the base model (up to 2048x2048, 2752x1536 16:9 and portrait ratios).
- Transparency survives the acceleration — RGBA output works as on the base model.

### img2img notes

Same pipeline as Qwen Image 2.1: up to 10 references addressed as `<image1> … <image10>`, and `resolution` sets the reference resize budget (0 keeps native sizes). The output canvas comes from the EmptyLatentImage width/height, 1024×1280 by default. LoRAs stack ahead of `QwenImage21Cache`.

### ComfyUI notes

- The Turbo LoRA is an alternative to the Turbo checkpoint, not an add-on. Load `qwen_image_2.1_turbo_lora_avg_rank_178_bf16.safetensors` on the base Qwen Image 2.1 transformer; stacking it on this checkpoint double-distills the model. The app hides it for this checkpoint and the API rejects it.
- The edit graph includes `QwenImage21Cache`, a per-run KV prefix cache (`device: auto`, `dtype: default` = lossless). It stays active with LoRA weight patches. The Images page exposes **KV cache: Off**, which recomputes the prefix every step — use it to rule the cache in or out when a LoRA makes edits look brush-stroked or pixelated.
- Custom sigmas are only used by this Turbo checkpoint's edit graph (the official 8-step curve). The base `qwen_image_2_1` edit graph uses a normal KSampler with the chosen sampler/scheduler; sigma resampling is not involved there.
- Known ComfyUI bug ([#16731](https://github.com/Comfy-Org/ComfyUI/issues/16731)): INT8 + convrot UNETs can silently corrupt output after a few warm runs once a LoRA is applied — color wash, mush, pixelated or brush-stroked texture. Restart ComfyUI, or switch to `qwen_image_2.1_turbo_bf16.safetensors`.

## 6. MOSS Image

### Profile at a glance

| Field | Value |
| --- | --- |
| Official name | OpenMOSS MOSS-Image-SFT |
| Developer | OpenMOSS |
| Architecture | 5B flow-matching DiT — text rendering and layout control from plain captions |
| ComfyUI loader nodes | UNETLoader + CLIPLoader (type `moss_image`) + VAELoader |
| CLIP type | `moss_image` |
| Steps | 25 (T2I) / 30 (edit) |
| CFG | 2.5 (T2I) / 4.0 (edit) |
| Sampler/Scheduler | er_sde / simple (T2I); euler / normal (edit) |
| Resolution | via EmptyFlux2LatentImage, multiples of 16; edit scales the reference to 1 MP and keeps its aspect |
| Negative prompt | supported — empty by default for T2I; the LoRA author's recommended line for edit |
| img2img support | supported with the edit LoRA (`moss_image_i2i_lora.json`), up to 4 references |
| Prompt enhancer | none — `qwen3.5_9b_w4a8_gptq.safetensors` is the text encoder, not an enhancer |
| Special constraints | SFT int8 + W4A8 GPTQ encoder + small Flux2 VAE by default; Base checkpoints and other precisions are pickable in the Files menu |

### Required files

| ComfyUI dir | File | Size | Source |
| --- | --- | --- | --- |
| `models/diffusion_models/` | `moss_image_sft_int8_convrot.safetensors` | 5.41 GB | `Comfy-Org/MOSS-Image/diffusion_models/` (alts: `moss_image_sft_bf16.safetensors` 10.16 GB; Base twins `moss_image_base_int8_convrot.safetensors` 5.41 GB / `moss_image_base_bf16.safetensors` 10.16 GB — pick via the Files menu) |
| `models/text_encoders/` | `qwen3.5_9b_w4a8_gptq.safetensors` | 7.34 GB | same repo `text_encoders/` (alts: int8 9.75 GB, bf16 19.31 GB) |
| `models/vae/` | `flux2-vae_small.safetensors` | 250 MB | same repo `vae/` (alt: `flux2-vae.safetensors` 336 MB) |
| `models/loras/` | `moss_image_edit_lora_rank_64_bf16.safetensors` | 297 MB | same repo `loras/` — required for image edit |
| `models/loras/` | `moss_image_color_depth_control.safetensors` | 313 MB | same repo `loras/` — optional color-depth control |

### Prompt format

Natural-language captions. The model is tuned for faithful text rendering and layout control — put any wording you want rendered in quotes and describe where it goes. For edits, describe only the change: `Change only the X to Y. Keep the character, face, hair, pose, background and composition unchanged.`

### Negative prompt handling

Supported. T2I runs CFG 2.5 with an empty negative (official default). Edit runs CFG 4.0 with the LoRA author's recommended negative: `nsfw, worst quality, bad anatomy, watermark, jpeg artifact`. The backend keeps the template negative when an empty value is submitted, so clearing the box does not silently remove it.

### Sampling guidance

- T2I: 25 steps, cfg 2.5, er_sde / simple, 1024x1024 by default (multiples of 16).
- Edit: 30 steps, cfg 4.0, euler / normal, denoise 1.0, SLG single layer 22 across the full schedule. Reference images are scaled to 1 MP before both encode nodes.
- The output canvas follows the first reference's aspect ratio (GetImageSize → EmptyFlux2LatentImage).

### ComfyUI notes

- Loader type must be `moss_image` on CLIPLoader — the text encoder is Qwen 3.5 9B with the MOSS chat template (open thinking block, last hidden state), not a Qwen3-VL model.
- Base vs SFT: the SFT checkpoint is fine-tuned from Base on curated data (clearer text grouping, more organized layouts). Both drop into the same templates; SFT is the official default and what the edit LoRA was trained against.
- `TextEncodeMOSSImageEdit` accepts `edit_format` `Moss-Image-Edit`, `ai-toolkit`, or `ai-toolkit (kv_cache off)`. Both encode nodes must match the LoRA: use `Moss-Image-Edit` with the shipped rank-64 LoRA.
- MOSS has no prompt enhancer. The W4A8 file is its text encoder; leaving it out is a missing-file error, not a PE toggle.
- License: Apache-2.0 (ungated repo).

## 7. FIBO Image 2.0

### Profile at a glance

| Field | Value |
| --- | --- |
| Official name | BRIA FIBO 2.0 Dev / Edit Turbo |
| Developer | BRIA AI |
| Architecture | 8B flow-matching DiT + Qwen3-VL 4B text encoder |
| ComfyUI loader nodes | UNETLoader + CLIPLoader (type `fibo2`) + VAELoader |
| CLIP type | `fibo2` |
| Steps | 30 (Dev T2I) / 50 (Dev edit) / 4 (Edit Turbo) |
| CFG | 5.0 (Dev) / 1.0 (Edit Turbo) |
| Sampler/Scheduler | euler / simple |
| Resolution | T2I 1024x1024 by default; edits follow the first reference's aspect ratio at about 1 MP |
| Negative prompt | supported; Dev edit ships Bria's structured VGL negative, Edit Turbo runs at CFG 1.0 |
| img2img support | supported — up to 10 references via `<image_1>`, `<image_2>`, … |
| Special constraints | `TextEncodeFibo2` emits positive, negative, and the starting latent; edit nodes crop/scale references themselves; CC BY-NC 4.0 |

### Required files

| ComfyUI dir | File | Size | Source |
| --- | --- | --- | --- |
| `models/diffusion_models/` | `fibo2_dev_int8_convrot.safetensors` | 8.41 GB | `Comfy-Org/Fibo-2.0/diffusion_models/` (alt: `fibo2_dev_bf16.safetensors` 16.45 GB) |
| `models/diffusion_models/` | `fibo2_edit_turbo_int8_convrot.safetensors` | 8.41 GB | same repo (alt: `fibo2_edit_turbo_bf16.safetensors` 16.45 GB) |
| `models/text_encoders/` | `qwen3vl_4b_int8_convrot.safetensors` | 4.86 GB | same repo `text_encoders/` (alt: `qwen3vl_4b_bf16.safetensors` 8.88 GB) |
| `models/vae/` | `flux2-vae.safetensors` | 336 MB | same repo `vae/` (same file as Flux 3 Klein / Ideogram 4.6) |
| `models/loras/` | `fibo_2.0_turbo_lora_avg_rank_270_bf16.safetensors` | 1.99 GB | same repo `loras/` — optional 4-step turbo LoRA for Dev |

### Prompt format

A plain instruction or a structured VGL JSON caption. FIBO was trained on VGL (Visual GenAI Language): objects, background, lighting, aesthetics, and photographic characteristics as separate fields. Dev edits work best when the prompt describes the final state of the changed region; avoid "keep unchanged" phrasing. Dev's default negative is Bria's full VGL negative describing the artifacts to avoid.

### Negative prompt handling

Supported. The Dev edit template embeds Bria's 802-character structured VGL negative; the backend preserves it when the user leaves the negative empty. Typing any negative replaces it. Edit Turbo runs at CFG 1.0, so its negative branch is unused.

### Sampling guidance

- Dev T2I: 30 steps, cfg 5.0, euler / simple. Dev edits: 50 steps, cfg 5.0.
- Edit Turbo: 4 steps, cfg 1.0, euler / simple, empty negative.
- Edits start from noise with the reference attached as a latent; the strength slider is hidden and denoise is forced to 1.0.
- Multiple references are addressed in the prompt as `<image_1>`, `<image_2>`, …; `TextEncodeFibo2` scales each one to its trained size.

### ComfyUI notes

- `TextEncodeFibo2` feeds KSampler's `positive`, `negative`, and `latent_image` directly. There is no separate EmptyLatent node in edit graphs.
- T2I uses the same node with no images and explicit width/height (0 would mean the trained size for a 1:1 canvas).
- `fibo2` is the CLIPLoader type for both checkpoints; the Edit Turbo checkpoint is a separate diffusion model, not a LoRA on Dev.
- License: CC BY-NC 4.0 (non-commercial). Commercial use requires a separate BRIA agreement.

## 8. MiniMax H3 Image

### Profile at a glance

| Field | Value |
| --- | --- |
| Official name | MiniMax H3 Image |
| Developer | MiniMax |
| Architecture | 33.1B DiT + Qwen3-VL 32B text encoder + single-frame image VAE |
| ComfyUI loader nodes | UNETLoader + CLIPLoader (type `minimax`) + VAELoader + `MiniMaxH3ImageConditioning` |
| CLIP type | `minimax` |
| Steps | 6 (distilled) |
| CFG | 1.0 (fixed — the model has no classifier-free guidance branch) |
| Sampler/Scheduler | euler / simple |
| Resolution | 2048×2048 T2I default; edits start at the tested 1024×1280 and can be raised; ~4 MP to 20 MP works, ~16 MP gives the most detail |
| Negative prompt | ignored; `ConditioningZeroOut` supplies the unused negative branch |
| img2img support | supported — up to 10 references; image 1 is the edit target, others are `<Picture 2>`, `<Picture 3>`, … |
| Special constraints | Requires ComfyUI ≥ 0.45.0; width/height must be multiples of 32 |

### Required files

| ComfyUI dir | File | Size | Source |
| --- | --- | --- | --- |
| `models/diffusion_models/` | `minimax_h3_image_pruned_w4a8.safetensors` | 12.55 GB | `Comfy-Org/MiniMax-H3-Image/diffusion_models/` (alt: `minimax_h3_image_pruned_int8_convrot.safetensors` 21.0 GB, `minimax_h3_image_pruned_bf16.safetensors` 40.2 GB) |
| `models/text_encoders/` | `qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors` | 15.69 GB | same repo `text_encoders/` (alt: `qwen3vl_32b_minimax_h3_int8_convrot.safetensors` 27.1 GB, or `AX1Y2JP/MiniMax-H3-W4A8-ConvRot/text_encoders/qwen3vl_32b_minimax_h3_w4a8_mixed.safetensors` 16.5 GB) |
| `models/vae/` | `minimax_h3_image_vae_fp16.safetensors` | 1.17 GB | same repo `vae/` |

Optional prompt enhancer: `models/text_encoders/qwen3.5_9b_w4a8_gptq.safetensors` (7.34 GB, same repo `text_encoders/`). It powers the Enhance toggle and is not needed for normal generation.

### Prompt format

Natural language. The model handles long, specific prompts well and renders in-image text. For edits, image 1 is the picture being edited and every reference is addressed by label: `<Picture 1>`, `<Picture 2>`, … The image VAE anchors the references as latents, so identity and layout stay close to the source.

Enhance prompt follows the official H3 template: Qwen 3.5 9B expands the request through `TextGenerateV2`, the response is parsed as JSON, and `expanded_caption` replaces the raw prompt in `MiniMaxH3ImageConditioning`. For edits the same reference images are wired into both `TextGenerateV2` and the conditioning node. The model also returns an `aspect_ratio` key, which LazyComfy ignores because the size picker controls the canvas.

### Negative prompt handling

Ignored. CFG is fixed at 1.0 and the template zeroes out the negative branch.

### Sampling guidance

- 6 steps at CFG 1.0, euler / simple. More steps do not improve quality.
- The model is tuned around a 2048×2048 pixel area. The 16 MP presets (4096×4096, 4736×3552, 5472×3072, 6272×2688) give the most detail when VRAM allows.
- Edits start from noise with the reference latents attached; the strength slider is hidden and denoise is forced to 1.0. Edit defaults to 1024×1280; raise width/height when you need more detail.
- Batch is fixed at 1 because the conditioning node emits a single latent.

### ComfyUI notes

- `MiniMaxH3ImageConditioning` returns the positive conditioning and the starting latent. Connect its outputs directly to KSampler and wrap the positive in `ConditioningZeroOut` for the negative input.
- Width and height 0 would use image 1's scaled size (or 2048×2048 without images); LazyComfy always sends explicit values rounded to a multiple of 32.
- The W4A8 file is the diffusion model; the NVFP4 file is the text encoder, not a prompt enhancer. The separate `qwen3.5_9b_w4a8_gptq.safetensors` is the optional prompt enhancer.
- The W4A8 text encoder (`qwen3vl_32b_minimax_h3_w4a8_mixed.safetensors`, 16.5 GB) is from `AX1Y2JP/MiniMax-H3-W4A8-ConvRot`; pick it in the Files menu on Ampere and newer cards. It carries `comfy_quant` metadata and loads natively in stock ComfyUI.

## 9. Model downloader

The download button in the top bar opens a catalog of Hugging Face mirrors maintained by Comfy-Org. Each family lists its diffusion-model precision variants, text encoders, VAEs (and the published LoRAs — wiring them into the UI is future work). Downloads stream to `<file>.part` in the standard ComfyUI models folder and are renamed atomically when complete; the file list under each model card refreshes automatically.

| Family | Repo(s) | Variants |
| --- | --- | --- |
| Z Image Turbo | `Comfy-Org/z_image_turbo` (all files under `split_files/`) | unet: bf16 12.3 GB / int8+convrot 6.2 GB / nvfp4 4.5 GB; TE: bf16 8.0 GB / fp8 5.6 GB / fp4 3.5 GB; VAE `ae.safetensors`; distill patch LoRA |
| Krea 2 Turbo | `Comfy-Org/Krea-2` (flat) | unet: turbo bf16 26.3 GB / fp8 13.1 GB / int8 13.5 GB / mxfp8 13.5 GB / nvfp4 7.7 GB, plus raw (untrained-base) bf16/fp8/int8 for LoRA training; TE: bf16 8.9 GB / fp8 5.2 GB; VAE `qwen_image_vae.safetensors` (the only VAE published for Krea); 11 LoRAs (9 style + turbo + style-reference) |
| Flux 3 Klein | `black-forest-labs/flux-3-image-klein-comfy` (GATED, FLUX Kommunity license) | unet: distilled sd int8 5.8 GB / bf16 11.1 GB / nvfp4 5.3 GB; TE Qwen3-VL-4B: int8 4.9 GB / bf16 8.9 GB; prompt upsampler int8 9.8 GB; VAE `flux2-vae.safetensors` |
| Ideogram 4.6 | `ideogram-ai/Ideogram-4.6-dev-Comfy` (GATED) + `Comfy-Org/Qwen3-VL` + `Comfy-Org/flux2-dev` | unet `ideogram_4.6_int8_convrot.safetensors` 8.9 GB / `ideogram_4.6_bf16.safetensors` 17.3 GB; TE `qwen3vl_8b_int8_convrot.safetensors` 8.7 GB / `qwen3vl_8b_bf16.safetensors` 16.3 GB; magic-prompt LoRA `qwen3vl_8b_ideogram_4.6_magic_prompt_lora_bf16.safetensors` 0.8 GB; VAE `flux2-vae.safetensors` |
| Qwen Image 2.1 Turbo | `Comfy-Org/Qwen-Image-2.1` (flat) | unet: turbo bf16 14.23 GB / turbo int8+convrot 7.26 GB; LoRA `qwen_image_2.1_turbo_lora_avg_rank_178_bf16.safetensors` 913 MB; TE + VAE shared with base 2.1 |
| Qwen 2.1 prompt enhancer | `Comfy-Org/Qwen-Image-2.1` `text_encoders/` | `qwen3.5_9b_qwen_image_2.1_pe_i2i.int8_convrot.safetensors` 9.47 GB (edit) + `qwen3.5_9b_qwen_image_2.1_pe_t2i.int8_convrot.safetensors` 9.47 GB (T2I); shared by base 2.1 and Turbo; opt-in via the Enhance toggle |
| MOSS Image | `Comfy-Org/MOSS-Image` (flat) | unet: SFT int8+convrot 5.41 GB / SFT bf16 10.16 GB + Base twins at the same sizes (Files menu); TE: `qwen3.5_9b_w4a8_gptq.safetensors` 7.34 GB / int8 9.75 GB / bf16 19.31 GB; edit LoRA 297 MB; color-depth LoRA 313 MB; VAE `flux2-vae_small.safetensors` 250 MB / `flux2-vae.safetensors` 336 MB |
| FIBO Image 2.0 | `Comfy-Org/Fibo-2.0` (flat) | unet: Dev int8+convrot 8.41 GB / bf16 16.45 GB; Edit Turbo int8+convrot 8.41 GB / bf16 16.45 GB; TE Qwen3-VL-4B: int8 4.86 GB / bf16 8.88 GB; turbo LoRA 1.99 GB; VAE `flux2-vae.safetensors` 336 MB |
| MiniMax H3 Image | `Comfy-Org/MiniMax-H3-Image` | unet: W4A8 12.55 GB / int8+convrot 20.98 GB / bf16 40.23 GB; TE Qwen3-VL 32B: nvfp4-awq 15.69 GB / int8+convrot 27.14 GB / W4A8 16.48 GB (`AX1Y2JP/MiniMax-H3-W4A8-ConvRot`); prompt enhancer Qwen 3.5 9B W4A8 7.34 GB; VAE `minimax_h3_image_vae_fp16.safetensors` 1.17 GB |

Notes:

- Sizes are exact bytes from the Hugging Face tree API (verified 2026-08-02) except Flux 3 Klein (rounded GB from the repo card, 2026-10-15), MOSS Image and FIBO Image 2.0 (verified 2026-10-27), MiniMax H3 Image (verified 2026-11-11), and Ideogram 4.6 (rounded GB from official release docs, verified 2026-12-10). All repos are ungated except Flux 3 Klein (gated — needs license acceptance + token) and Ideogram 4.6 (gated — accept the Ideogram 4.6 terms + token).
- "nvfp4" variants require NVIDIA RTX 40-series or newer (hardware fp4). "convrot" is a conv-rotation quantization of the linear layers.
- Krea "raw" checkpoints are the base (non-distilled) weights — 52 steps, not 8 — useful for training LoRAs, not for the default workflow.
- Ideogram 4.6 needs only one diffusion checkpoint; no unconditional twin. Keep diffusion and text-encoder precision pairings supported by the release (int8 + int8, bf16 + bf16).
- Flux2 VAE (`flux2-vae.safetensors`) is shared between Flux 3 Klein, Ideogram 4.6, FIBO Image 2.0 and MOSS Image — downloading it once marks all four families complete. MOSS defaults to the small variant (`flux2-vae_small.safetensors`), so it still needs that file unless you pin the full VAE in the Files menu.
- The Enhance toggle (Ideogram 4.6 / Qwen 2.1 / Turbo / Flux 3 Klein / MiniMax H3 Image) rewrites the prompt first, mirroring the official templates. Ideogram 4.6 uses its CLIP-only magic-prompt LoRA on the base Qwen3-VL-8B, not a second base encoder; Qwen and Flux use matching PE checkpoints; MiniMax uses its matching PE checkpoint + H3 JSON contract. Needs the matching adapter file above; without it, generation refuses with a missing-file error naming it. Terse instructions ("uncrop", "make it red") measurably need it; explicit descriptions, literal copy, hex codes and existing JSON captions work without it. MOSS has no enhancer.
- Model cards can override sampling defaults per mode (`mode_defaults`), used by MOSS (T2I vs edit) and FIBO (Dev T2I vs 50-step edit). The UI applies them when the model or mode changes.
- The `Files` menu under each model card lets you pin a specific installed variant (e.g. a smaller int8 unet) — the choice is sent as `files` in generate and overrides the template default for that kind only.
- `LAZYCOMFY_HUB_BASE` overrides the mirror base URL; `LAZYCOMFY_MODELS_DIR` points downloads at a custom models root when running outside ComfyUI.
