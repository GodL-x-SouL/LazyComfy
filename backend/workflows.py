import copy
import json
import logging
import os
import random
import time

from . import LazyComfyError
from .config import WORKFLOWS_DIR
from .models import get_model

logger = logging.getLogger("lazycomfy")

WORKFLOWS = {
    "z_image_turbo_t2i": {
        "model_id": "z_image_turbo",
        "mode": "t2i",
        "file": "z_image_turbo_t2i.json",
        "output_node": "10",
        "fill": {
            "prompt": [("4", "text")],
            "width": [("6", "width")],
            "height": [("6", "height")],
            "batch": [("6", "batch_size")],
            "seed": [("8", "seed")],
            "steps": [("8", "steps")],
            "cfg": [("8", "cfg")],
            "sampler": [("8", "sampler_name")],
            "scheduler": [("8", "scheduler")],
            "denoise": [("8", "denoise")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "krea_2_turbo_t2i": {
        "model_id": "krea_2_turbo",
        "mode": "t2i",
        "file": "krea_2_turbo_t2i.json",
        "output_node": "9",
        "fill": {
            "prompt": [("4", "text")],
            "width": [("6", "width")],
            "height": [("6", "height")],
            "batch": [("6", "batch_size")],
            "seed": [("7", "seed")],
            "steps": [("7", "steps")],
            "cfg": [("7", "cfg")],
            "sampler": [("7", "sampler_name")],
            "scheduler": [("7", "scheduler")],
            "denoise": [("7", "denoise")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "flux_3_klein_t2i": {
        "model_id": "flux_3_klein",
        "mode": "t2i",
        "file": "flux_3_klein_t2i.json",
        "output_node": "9",
        "fill": {
            "prompt": [("4", "text")],
            "width": [("6", "width")],
            "height": [("6", "height")],
            "batch": [("6", "batch_size")],
            "seed": [("7", "seed")],
            "steps": [("7", "steps")],
            "cfg": [("7", "cfg")],
            "sampler": [("7", "sampler_name")],
            "scheduler": [("7", "scheduler")],
            "denoise": [("7", "denoise")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "flux_3_klein_i2i": {
        "model_id": "flux_3_klein",
        "mode": "i2i",
        "file": "flux_3_klein_i2i.json",
        "output_node": "9",
        "fill": {
            "prompt": [("4", "text")],
            "image": [("5", "image")],
            "seed": [("7", "seed")],
            "steps": [("7", "steps")],
            "cfg": [("7", "cfg")],
            "sampler": [("7", "sampler_name")],
            "scheduler": [("7", "scheduler")],
            "denoise": [("7", "denoise")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "ideogram_4_6_t2i": {
        "model_id": "ideogram_4_6",
        "mode": "t2i",
        "file": "ideogram_4_6_t2i.json",
        "output_node": "12",
        "fill": {
            "prompt": [("4", "text")],
            "width": [("5", "width"), ("7", "width")],
            "height": [("5", "height"), ("7", "height")],
            "batch": [("5", "batch_size")],
            "seed": [("9", "noise_seed")],
            "steps": [("7", "steps")],
            "sampler": [("6", "sampler_name")],
            "mu": [("7", "mu")],
            "std": [("7", "std")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "ideogram_4_6_i2i": {
        "model_id": "ideogram_4_6",
        "mode": "i2i",
        "file": "ideogram_4_6_i2i.json",
        "output_node": "13",
        "fill": {
            "prompt": [("4", "text")],
            "image": [("14", "image")],
            "seed": [("9", "noise_seed")],
            "steps": [("7", "steps")],
            "sampler": [("6", "sampler_name")],
            "mu": [("7", "mu")],
            "std": [("7", "std")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    # ---- Qwen Image 2.1 (official nodes: TextEncodeQwenImage21 + QwenImage21Cache) ----
    # The cache node only pays off for edits, so T2I runs the bare UNET.
    "qwen_image_2_1_t2i": {
        "model_id": "qwen_image_2_1",
        "mode": "t2i",
        "file": "qwen_image_2_1_t2i.json",
        "output_node": "8",
        "fill": {
            "prompt": [("4", "prompt")],
            "negative_prompt": [("4", "negative_prompt")],
            "width": [("5", "width")],
            "height": [("5", "height")],
            "batch": [("5", "batch_size")],
            "seed": [("6", "seed")],
            "steps": [("6", "steps")],
            "cfg": [("6", "cfg")],
            "sampler": [("6", "sampler_name")],
            "scheduler": [("6", "scheduler")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "qwen_image_2_1_i2i": {
        "model_id": "qwen_image_2_1",
        "mode": "i2i",
        "file": "qwen_image_2_1_i2i.json",
        "output_node": "10",
        "fill": {
            "prompt": [("4", "prompt")],
            "negative_prompt": [("4", "negative_prompt")],
            "resolution": [("4", "resolution")],
            "image": [("5", "image")],
            "width": [("6", "width")],
            "height": [("6", "height")],
            "seed": [("8", "seed")],
            "steps": [("8", "steps")],
            "cfg": [("8", "cfg")],
            "sampler": [("8", "sampler_name")],
            "scheduler": [("8", "scheduler")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
            # QwenImage21Cache: "off" recomputes the KV prefix every step.
            # Exposed so users can rule the cache in/out when a LoRA makes
            # edits look brush-stroked or pixelated.
            "qwen_cache": [("7", "device")],
        },
    },
    # ---- Qwen Image 2.1 Turbo (official 8-step distilled checkpoint) ----
    "qwen_image_2_1_turbo_t2i": {
        "model_id": "qwen_image_2_1_turbo",
        "mode": "t2i",
        "file": "qwen_image_2_1_turbo_t2i.json",
        "output_node": "8",
        "fill": {
            "prompt": [("4", "prompt")],
            "negative_prompt": [("4", "negative_prompt")],
            "width": [("5", "width")],
            "height": [("5", "height")],
            "batch": [("5", "batch_size")],
            "seed": [("6", "seed")],
            "steps": [("6", "steps")],
            "cfg": [("6", "cfg")],
            "sampler": [("6", "sampler_name")],
            "scheduler": [("6", "scheduler")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "qwen_image_2_1_turbo_i2i": {
        "model_id": "qwen_image_2_1_turbo",
        "mode": "i2i",
        "file": "qwen_image_2_1_turbo_i2i.json",
        "output_node": "14",
        "manual_sigmas": True,
        "fill": {
            "prompt": [("4", "prompt")],
            "negative_prompt": [("4", "negative_prompt")],
            "resolution": [("4", "resolution")],
            "image": [("5", "image")],
            "width": [("6", "width")],
            "height": [("6", "height")],
            "seed": [("11", "noise_seed")],
            # steps selects the schedule length and is expanded into "sigmas" below.
            "steps": [],
            "sigmas": [("10", "sigmas")],
            "cfg": [("8", "cfg")],
            "sampler": [("9", "sampler_name")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
            "qwen_cache": [("7", "device")],
            # Empty target: carried into params for diagnostics, not filled.
            "qwen_sigmas": [],
        },
    },
    # ---- MOSS Image (OpenMOSS SFT; T2I official 25/2.5, edit LoRA 30/4) ----
    "moss_image_t2i": {
        "model_id": "moss_image",
        "mode": "t2i",
        "file": "moss_image_t2i.json",
        "output_node": "29",
        "fill": {
            "prompt": [("4", "text")],
            "negative_prompt": [("5", "text")],
            "width": [("6", "width")],
            "height": [("6", "height")],
            "batch": [("6", "batch_size")],
            "seed": [("16", "seed")],
            "steps": [("16", "steps")],
            "cfg": [("16", "cfg")],
            "sampler": [("16", "sampler_name")],
            "scheduler": [("16", "scheduler")],
            "denoise": [("16", "denoise")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "moss_image_i2i_lora": {
        "model_id": "moss_image",
        "mode": "i2i",
        "file": "moss_image_i2i_lora.json",
        "output_node": "9",
        "fill": {
            "prompt": [("39", "prompt")],
            "negative_prompt": [("36", "prompt")],
            "seed": [("37", "seed")],
            "steps": [("37", "steps")],
            "cfg": [("37", "cfg")],
            "sampler": [("37", "sampler_name")],
            "scheduler": [("37", "scheduler")],
            "denoise": [("37", "denoise")],
            "image": [("8", "image")],
            "unet_file": [("30", "unet_name")],
            "clip_file": [("33", "clip_name")],
            "vae_file": [("34", "vae_name")],
        },
    },
    # ---- FIBO Image 2.0 (BRIA Dev + Edit Turbo) ----
    "fibo2_t2i": {
        "model_id": "fibo2",
        "mode": "t2i",
        "file": "fibo2_t2i.json",
        "output_node": "7",
        "fill": {
            "prompt": [("4", "prompt")],
            "negative_prompt": [("4", "negative_prompt")],
            "width": [("4", "width")],
            "height": [("4", "height")],
            "batch": [("4", "batch_size")],
            "seed": [("5", "seed")],
            "steps": [("5", "steps")],
            "cfg": [("5", "cfg")],
            "sampler": [("5", "sampler_name")],
            "scheduler": [("5", "scheduler")],
            "denoise": [("5", "denoise")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "fibo2_dev_i2i": {
        "model_id": "fibo2",
        "mode": "i2i",
        "file": "fibo2_dev_i2i.json",
        "output_node": "7",
        "fill": {
            "prompt": [("4", "prompt")],
            "negative_prompt": [("4", "negative_prompt")],
            "seed": [("5", "seed")],
            "steps": [("5", "steps")],
            "cfg": [("5", "cfg")],
            "sampler": [("5", "sampler_name")],
            "scheduler": [("5", "scheduler")],
            "denoise": [("5", "denoise")],
            "image": [("10", "image")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "fibo2_edit_turbo_i2i": {
        "model_id": "fibo2_edit_turbo",
        "mode": "i2i",
        "file": "fibo2_edit_turbo_i2i.json",
        "output_node": "7",
        "fill": {
            "prompt": [("4", "prompt")],
            "negative_prompt": [("4", "negative_prompt")],
            "seed": [("5", "seed")],
            "steps": [("5", "steps")],
            "cfg": [("5", "cfg")],
            "sampler": [("5", "sampler_name")],
            "scheduler": [("5", "scheduler")],
            "denoise": [("5", "denoise")],
            "image": [("10", "image")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    # ---- MiniMax H3 Image (MiniMaxH3ImageConditioning) ----
    "minimax_h3_image_t2i": {
        "model_id": "minimax_h3_image",
        "mode": "t2i",
        "file": "minimax_h3_image_t2i.json",
        "output_node": "8",
        "fill": {
            "prompt": [("4", "prompt")],
            "width": [("4", "width")],
            "height": [("4", "height")],
            "seed": [("6", "seed")],
            "steps": [("6", "steps")],
            "cfg": [("6", "cfg")],
            "sampler": [("6", "sampler_name")],
            "scheduler": [("6", "scheduler")],
            "denoise": [("6", "denoise")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "minimax_h3_image_i2i": {
        "model_id": "minimax_h3_image",
        "mode": "i2i",
        "file": "minimax_h3_image_i2i.json",
        "output_node": "9",
        "fill": {
            "prompt": [("5", "prompt")],
            "width": [("5", "width")],
            "height": [("5", "height")],
            "image": [("4", "image")],
            "seed": [("7", "seed")],
            "steps": [("7", "steps")],
            "cfg": [("7", "cfg")],
            "sampler": [("7", "sampler_name")],
            "scheduler": [("7", "scheduler")],
            "denoise": [("7", "denoise")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    # ---- Ming Image 0.2 Design (inclusionAI / Ant Ling) ----
    # CFG-free guidance-distilled chain: BasicGuider + SamplerCustomAdvanced,
    # per the official 0.2 templates. Edit pins the LCM sampler.
    "ming_image_t2i": {
        "model_id": "ming_image",
        "mode": "t2i",
        "file": "ming_image_t2i.json",
        "output_node": "14",
        "fill": {
            "prompt": [("4", "text")],
            "width": [("5", "width"), ("7", "width")],
            "height": [("5", "height"), ("7", "height")],
            "batch": [("5", "batch_size")],
            "seed": [("10", "noise_seed")],
            "steps": [("8", "steps")],
            "sampler": [("9", "sampler_name")],
            "scheduler": [("8", "scheduler")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    "ming_image_i2i": {
        "model_id": "ming_image",
        "mode": "i2i",
        "file": "ming_image_i2i.json",
        "output_node": "15",
        "fill": {
            "prompt": [("4", "prompt")],
            "image": [("5", "image")],
            "width": [("6", "width"), ("8", "width")],
            "height": [("6", "height"), ("8", "height")],
            "seed": [("11", "noise_seed")],
            "steps": [("9", "steps")],
            "scheduler": [("9", "scheduler")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
        },
    },
    # ---- Video: MiniMax H3 ----
    "minimax_h3_t2v": {
        "model_id": "minimax_h3",
        "mode": "t2i",
        "file": "minimax_h3_t2v.json",
        "output_node": "15",
        "fill": {
            "prompt": [("5", "prompt")],
            "width": [("5", "width")],
            "height": [("5", "height")],
            "length": [("5", "length")],
            "seed": [("7", "noise_seed")],
            "steps": [("9", "steps")],
            "sampler": [("8", "sampler_name")],
            "scheduler": [("9", "scheduler")],
            "fps": [("14", "fps")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
            "audio_vae_file": [("4", "vae_name")],
        },
    },
    "minimax_h3_i2v": {
        "model_id": "minimax_h3",
        "mode": "i2i",
        "file": "minimax_h3_i2v.json",
        "output_node": "16",
        "fill": {
            "prompt": [("6", "prompt")],
            "width": [("6", "width")],
            "height": [("6", "height")],
            "length": [("6", "length")],
            "image": [("5", "image")],
            "seed": [("8", "noise_seed")],
            "steps": [("10", "steps")],
            "sampler": [("9", "sampler_name")],
            "scheduler": [("10", "scheduler")],
            "fps": [("15", "fps")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
            "audio_vae_file": [("4", "vae_name")],
        },
    },
    # ---- Video: LTX 2.5 (two-stage latent upscale) ----
    "ltx_2_5_t2v": {
        "model_id": "ltx_2_5",
        "mode": "t2i",
        "file": "ltx_2_5_t2v.json",
        "output_node": "29",
        "fill": {
            "prompt": [("5", "text")],
            "width_half": [("7", "width")],
            "height_half": [("7", "height")],
            "length": [("7", "length"), ("8", "frames_number")],
            "fps": [("8", "frame_rate"), ("10", "frame_rate"), ("28", "fps")],
            "seed": [("14", "noise_seed")],
            "seed_refine": [("22", "noise_seed")],
            "sigmas_base": [("12", "sigmas")],
            "sigmas_refine": [("20", "sigmas")],
            "sampler": [("13", "sampler_name"), ("21", "sampler_name")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
            "audio_vae_file": [("4", "vae_name")],
            "latent_upscale_file": [("17", "model_name")],
        },
    },
    "ltx_2_5_i2v": {
        "model_id": "ltx_2_5",
        "mode": "i2i",
        "file": "ltx_2_5_i2v.json",
        "output_node": "33",
        "fill": {
            "prompt": [("7", "text")],
            "image": [("5", "image")],
            "width_half": [("9", "width")],
            "height_half": [("9", "height")],
            "length": [("9", "length"), ("10", "frames_number")],
            "fps": [("10", "frame_rate"), ("13", "frame_rate"), ("32", "fps")],
            "seed": [("17", "noise_seed")],
            "seed_refine": [("26", "noise_seed")],
            "sigmas_base": [("15", "sigmas")],
            "sigmas_refine": [("24", "sigmas")],
            "sampler": [("16", "sampler_name"), ("25", "sampler_name")],
            "unet_file": [("1", "unet_name")],
            "clip_file": [("2", "clip_name")],
            "vae_file": [("3", "vae_name")],
            "audio_vae_file": [("4", "vae_name")],
            "latent_upscale_file": [("20", "model_name")],
        },
    },
}

_PE_FILE_PREFIX = {"qwen_image_2_1": "qwen", "qwen_image_2_1_turbo": "qwen", "flux_3_klein": "flux3"}

_PE_TEXT_CACHE = {}


def _pe_text(name):
    if name not in _PE_TEXT_CACHE:
        path = os.path.join(WORKFLOWS_DIR, name)
        try:
            with open(path, "r", encoding="utf-8") as fh:
                text = fh.read().strip()
        except OSError as e:
            raise LazyComfyError("template_not_found", f"Cannot load prompt-enhancer text {name}: {e}")
        if not text:
            raise LazyComfyError("template_not_found", f"Prompt-enhancer text {name} is empty")
        _PE_TEXT_CACHE[name] = text
    return _PE_TEXT_CACHE[name]


def _pe_system_prompt(model_id, mode):
    prefix = _PE_FILE_PREFIX.get(model_id, "qwen")
    return _pe_text(f"{prefix}_pe_system_{mode}.txt")


file_class_inputs = {
    "UNETLoader": "unet_name",
    "CLIPLoader": "clip_name",
    "VAELoader": "vae_name",
}


def load_template(template_id):
    desc = WORKFLOWS.get(template_id)
    if desc is None:
        raise LazyComfyError("template_not_found", f"Unknown workflow template: {template_id}")
    path = os.path.join(WORKFLOWS_DIR, desc["file"])
    try:
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, json.JSONDecodeError) as e:
        raise LazyComfyError("template_not_found", f"Cannot load template {template_id}: {e}")
    if not isinstance(data, dict) or not data:
        raise LazyComfyError("template_not_found", f"Template {template_id} is not a node dictionary")
    for node_id, node in data.items():
        if not isinstance(node, dict) or "class_type" not in node:
            raise LazyComfyError("template_not_found", f"Template {template_id} node {node_id} is missing class_type")
    return data


def list_workflows():
    out = []
    for template_id, desc in WORKFLOWS.items():
        try:
            data = load_template(template_id)
        except LazyComfyError as e:
            logger.warning("LazyComfy: skipping workflow %s: %s", template_id, e.message)
            continue
        out.append({
            "id": template_id,
            "model_id": desc["model_id"],
            "mode": desc["mode"],
            "output_node": desc["output_node"],
            "node_count": len(data),
            "class_types": sorted({node["class_type"] for node in data.values()}),
        })
    return out


# Qwen Image 2.1 Turbo's official 8-step distilled schedule (ManualSigmas).
# ManualSigmas takes the comma-separated string form, so resample the curve
# when the requested step count differs.
_QWEN_21_TURBO_SIGMAS = (1.0, 0.978453, 0.95418, 0.926626, 0.89508, 0.845148, 0.704534, 0.414568, 0.0)


def _fmt_sigma(value):
    text = f"{value:.6f}".rstrip("0").rstrip(".")
    return text if "." in text else text + ".0"


def resample_sigmas(curve, steps):
    # Resample an official sigma curve when the requested step count differs.
    # The native step count produces the official strings unchanged.
    steps = max(1, int(steps))
    n = len(curve) - 1
    if steps == n:
        values = curve
    else:
        values = []
        for i in range(steps + 1):
            pos = i * n / steps
            j = min(int(pos), n - 1)
            frac = pos - j
            values.append(curve[j] * (1.0 - frac) + curve[j + 1] * frac)
    return ", ".join(_fmt_sigma(v) for v in values)


def build_workflow(template_id, params, files_ok=None):
    template = load_template(template_id)
    desc = WORKFLOWS[template_id]
    if desc.get("manual_sigmas"):
        params = dict(params)
        params["sigmas"] = resample_sigmas(_QWEN_21_TURBO_SIGMAS, params.get("steps", 8))
    out = copy.deepcopy(template)
    # Diagnostic: swap the official 8-step ManualSigmas curve for the standard
    # BasicScheduler (what a plain KSampler would use). Lets a user rule the
    # custom sigma schedule in or out when a LoRA corrupts turbo edits.
    if params.get("qwen_sigmas") == "basic" and desc.get("manual_sigmas"):
        params.pop("sigmas", None)  # BasicScheduler has no sigmas input
        node = out.get("10")
        if not isinstance(node, dict) or node.get("class_type") != "ManualSigmas":
            raise LazyComfyError("template_drift", "Template drift: node 10 is not ManualSigmas")
        node["class_type"] = "BasicScheduler"
        node["inputs"] = {
            "model": ["7", 0],
            "scheduler": str(params.get("scheduler") or "simple"),
            "steps": int(params.get("steps") or 8),
            "denoise": 1.0,
        }
    fill = desc["fill"]
    for key, value in params.items():
        if key == "images":
            # handled below for Qwen multi-image edit; skip generic fill
            continue
        targets = fill.get(key)
        if not targets:
            continue
        for node_id, input_name in targets:
            node = out.get(node_id)
            if node is None or not isinstance(node, dict) or "inputs" not in node or input_name not in node["inputs"]:
                raise LazyComfyError(
                    "template_drift",
                    f"Template {template_id} is missing fill target {node_id}.{input_name} for parameter '{key}'",
                )
            if key == "negative_prompt" and value == "" and isinstance(node["inputs"][input_name], str) and node["inputs"][input_name].strip():
                # Keep the template's official negative unless the user typed one.
                continue
            if isinstance(value, list):
                node["inputs"][input_name] = {"__value__": value}
            else:
                node["inputs"][input_name] = value

    loras = params.get("loras")
    if not loras and params.get("lora_name"):
        loras = [{"name": params["lora_name"], "strength": float(params.get("lora_strength", 1.0))}]
    # ---- Multi-image edit (up to 10, official encode nodes) ----
    # params["images"] is a list of 1..10 ComfyUI image paths (strings).
    # Qwen 2.1 (TextEncodeQwenImage21 node 4): Autogrow slots are flat dotted
    # keys "images.image_1" .. "images.image_10"; slot 1 reuses the template
    # LoadImage node 5 (filled via "image").
    # MiniMax H3 Image (MiniMaxH3ImageConditioning node 5): same 1-indexed
    # "images.image_N" slots; slot 1 reuses LoadImage node 4 through the
    # template's ImageScaleToTotalPixels node 10.
    # Flux 3 Klein (ReferenceMultiLatent node 17): slots are 0-indexed
    # "images.image0" .. "images.image9"; slot 0 reuses LoadImage node 5.
    # Extra slots 2..N get fresh LoadImage nodes 20..28 in all families.
    if template_id in ("qwen_image_2_1_i2i", "qwen_image_2_1_turbo_i2i", "minimax_h3_image_i2i", "flux_3_klein_i2i", "ming_image_i2i"):
        images = params.get("images")
        if isinstance(images, list) and len(images) > 1:
            max_images = 8 if template_id == "ming_image_i2i" else 10
            if len(images) > max_images:
                raise LazyComfyError("invalid_request", f"{desc['model_id']} supports at most {max_images} reference images")
            if template_id == "flux_3_klein_i2i":
                holder_id, holder_class = "17", "ReferenceMultiLatent"
            elif template_id == "minimax_h3_image_i2i":
                holder_id, holder_class = "5", "MiniMaxH3ImageConditioning"
            elif template_id == "ming_image_i2i":
                holder_id, holder_class = "4", "TextEncodeMingImageEdit"
            else:
                holder_id, holder_class = "4", "TextEncodeQwenImage21"
            holder = out.get(holder_id)
            if holder is None or holder.get("class_type") != holder_class:
                raise LazyComfyError("template_drift", f"Template {template_id} is missing {holder_class} node {holder_id}")
            for i, img_path in enumerate(images[1:], start=1):
                node_id = str(19 + i)  # 2nd image->20 … 10th image->28
                out[node_id] = {"class_type": "LoadImage", "inputs": {"image": img_path}}
                slot = f"images.image{i}" if template_id == "flux_3_klein_i2i" else f"images.image_{i + 1}"
                # MiniMax scales every picture through the template's
                # ImageScaleToTotalPixels node 10 (per extra copy 29..37, clear
                # of the PE ids 40-43): the conditioning node reads the vision
                # copy at a 1024 short edge anyway, so full-size uploads only
                # inflate the packed DiT sequence and the VAE encode.
                if template_id == "minimax_h3_image_i2i":
                    scale_template = out.get("10")
                    if scale_template is None or scale_template.get("class_type") != "ImageScaleToTotalPixels":
                        raise LazyComfyError("template_drift", f"Template {template_id} is missing ImageScaleToTotalPixels node 10")
                    scale_id = str(28 + i)
                    out[scale_id] = {"class_type": "ImageScaleToTotalPixels", "inputs": {
                        "image": [node_id, 0],
                        "upscale_method": scale_template["inputs"]["upscale_method"],
                        "megapixels": scale_template["inputs"]["megapixels"],
                        "resolution_steps": scale_template["inputs"]["resolution_steps"],
                    }}
                    holder["inputs"][slot] = [scale_id, 0]
                else:
                    holder["inputs"][slot] = [node_id, 0]
    # MOSS edit (TextEncodeMOSSImageEdit nodes 36/39): slots are 0-indexed
    # "images.image_0" .. "images.image_9"; every reference is scaled first.
    if template_id == "moss_image_i2i_lora":
        images = params.get("images")
        if isinstance(images, list) and len(images) > 1:
            scale_template = out["29"]["inputs"]
            for i, img_path in enumerate(images[1:], start=1):
                load_id, scale_id = str(60 + 2 * (i - 1)), str(61 + 2 * (i - 1))
                out[load_id] = {"class_type": "LoadImage", "inputs": {"image": img_path}}
                out[scale_id] = {"class_type": "ImageScaleToTotalPixels", "inputs": {
                    "image": [load_id, 0],
                    "upscale_method": scale_template["upscale_method"],
                    "megapixels": scale_template["megapixels"],
                    "resolution_steps": scale_template["resolution_steps"],
                }}
                slot = f"images.image_{i}"
                for holder_id in ("36", "39"):
                    holder = out[holder_id]
                    if holder.get("class_type") != "TextEncodeMOSSImageEdit":
                        raise LazyComfyError("template_drift", f"Template {template_id} is missing TextEncodeMOSSImageEdit node {holder_id}")
                    holder["inputs"][slot] = [scale_id, 0]
    # Ideogram 4.6 edit (ReferenceMultiLatent node 5): source first, then up
    # to 4 references. Conditioning receives 32 px-grid resized copies; magic
    # prompt receives originals in the same order. Snapback uses source only.
    if template_id == "ideogram_4_6_i2i":
        images = params.get("images")
        if isinstance(images, list) and len(images) > 1:
            if len(images) > 5:
                raise LazyComfyError("invalid_request", "ideogram_4_6 supports at most 5 reference images")
            holder = out.get("5")
            if holder is None or holder.get("class_type") != "ReferenceMultiLatent":
                raise LazyComfyError("template_drift", f"Template {template_id} is missing ReferenceMultiLatent node 5")
            for i, img_path in enumerate(images[1:], start=1):
                original_id = str(50 + 2 * (i - 1))
                resized_id = str(51 + 2 * (i - 1))
                out[original_id] = {"class_type": "LoadImage", "inputs": {"image": img_path}}
                out[resized_id] = {"class_type": "ResizeImageMaskNode", "inputs": {
                    "input": [original_id, 0],
                    "resize_type": "stretch to multiple",
                    "resize_type.multiple": 32,
                    "scale_method": "lanczos",
                }}
                holder["inputs"][f"images.image{i}"] = [resized_id, 0]
    # FIBO edit (TextEncodeFibo2 node 4): slots are 1-indexed
    # "images.image_1" .. "images.image_16"; the node crops them itself.
    if template_id in ("fibo2_dev_i2i", "fibo2_edit_turbo_i2i"):
        images = params.get("images")
        if isinstance(images, list) and len(images) > 1:
            holder = out.get("4")
            if holder is None or holder.get("class_type") != "TextEncodeFibo2":
                raise LazyComfyError("template_drift", f"Template {template_id} is missing TextEncodeFibo2 node 4")
            for i, img_path in enumerate(images[1:], start=1):
                node_id = str(60 + i - 1)
                out[node_id] = {"class_type": "LoadImage", "inputs": {"image": img_path}}
                holder["inputs"][f"images.image_{i + 1}"] = [node_id, 0]
    # ---- Prompt enhancer: Ideogram 4.6 magic prompt ----
    # The small magic-prompt adapter is a CLIP-only LoRA on the base Qwen3-VL-8B.
    # It rewrites the prompt for Ideogram46MagicPrompt; image conditioning uses
    # the unmodified CLIP from node 2, not the LoRA-patched CLIP.
    if params.get("enhance") and desc["model_id"] == "ideogram_4_6":
        model = get_model(desc["model_id"])
        pe_file = ((model or {}).get("pe") or {}).get(desc["mode"])
        if not pe_file:
            raise LazyComfyError("invalid_request", f"Prompt enhancement is not available for {desc['model_id']} / {desc['mode']}")
        for nid in ("40", "41"):
            if nid in out:
                raise LazyComfyError("template_drift", f"Template {template_id} already uses reserved node id {nid}")
        encode_node = out.get("4")
        if encode_node is None or encode_node.get("class_type") != "CLIPTextEncode" or "text" not in encode_node.get("inputs", {}):
            raise LazyComfyError("template_drift", f"Template {template_id} is missing CLIPTextEncode node 4 text input")
        clip_source = encode_node["inputs"].get("clip", ["2", 0])
        unet_id = next((node_id for node_id, node in out.items() if node.get("class_type") == "UNETLoader"), None)
        if unet_id is None:
            raise LazyComfyError("template_drift", f"Template {template_id} has no UNETLoader for the magic prompt LoRA")
        out["40"] = {"class_type": "LoraLoader", "inputs": {
            "model": [unet_id, 0],
            "clip": list(clip_source),
            "lora_name": pe_file,
            "strength_model": 0.0,
            "strength_clip": 1.0,
        }}
        magic_inputs = {
            "clip": ["40", 1],
            "prompt": params.get("prompt", ""),
            "seed": params["seed"] if params.get("seed") is not None else 0,
            "max_length": 8192,
            "temperature": 0.7,
            "top_k": 20,
            "top_p": 0.8,
        }
        if params.get("width") is not None:
            magic_inputs["width"] = params["width"]
        if params.get("height") is not None:
            magic_inputs["height"] = params["height"]
        if desc["mode"] == "i2i":
            raw_images = params.get("images")
            image_count = len(raw_images) if isinstance(raw_images, list) and raw_images else 1
            image_count = max(1, min(image_count, 5))
            magic_inputs["images.image1"] = ["14", 0]
            for i in range(1, image_count):
                original_id = str(50 + 2 * (i - 1))
                magic_inputs[f"images.image{i + 1}"] = [original_id, 0]
        out["41"] = {"class_type": "Ideogram46MagicPrompt", "inputs": magic_inputs}
        encode_node["inputs"]["text"] = ["41", 0]
    # ---- Prompt enhancer: MiniMax H3 Image ----
    # Official template: the long instruction is the TextGenerateV2 user prompt
    # (with "{input text}" replaced by the request) and the short JSON contract
    # is the system prompt. TextGenerateV2 returns {expanded_caption,
    # aspect_ratio}; only the caption is wired into MiniMaxH3ImageConditioning.
    # For edits every reference image goes to both TextGenerateV2 and the
    # conditioning node, in the same <Picture N> order.
    if params.get("enhance") and desc["model_id"] == "minimax_h3_image":
        model = get_model(desc["model_id"])
        pe_file = ((model or {}).get("pe") or {}).get(desc["mode"])
        if not pe_file:
            raise LazyComfyError("invalid_request", f"Prompt enhancement is not available for {desc['model_id']} / {desc['mode']}")
        for nid in ("40", "41", "42", "43"):
            if nid in out:
                raise LazyComfyError("template_drift", f"Template {template_id} already uses reserved node id {nid}")
        holder_id = "4" if desc["mode"] == "t2i" else "5"
        holder = out.get(holder_id)
        if holder is None or holder.get("class_type") != "MiniMaxH3ImageConditioning" or "prompt" not in holder.get("inputs", {}):
            raise LazyComfyError("template_drift", f"Template {template_id} is missing MiniMaxH3ImageConditioning node {holder_id} prompt input")
        out["40"] = {"class_type": "CLIPLoader", "inputs": {
            "clip_name": pe_file,
            "type": "minimax",
            "device": "default",
        }}
        out["41"] = {"class_type": "PrimitiveStringMultiline", "inputs": {"value": _pe_text("h3_pe_system.txt")}}
        tg_inputs = {
            "clip": ["40", 0],
            "prompt": _pe_text(f"h3_pe_prompt_{desc['mode']}.txt").replace("{input text}", params["prompt"]),
            "max_length": 8192 if desc["mode"] == "t2i" else 8196,
            "sampling_mode": "on",
            "sampling_mode.temperature": 1.0,
            "sampling_mode.top_k": 20,
            "sampling_mode.top_p": 0.95,
            "sampling_mode.min_p": 0.0,
            "sampling_mode.repetition_penalty": 1.0,
            "sampling_mode.presence_penalty": 0.0,
            "sampling_mode.seed": 0,
            "thinking": True,
            "use_default_template": True,
            "mtp": "auto",
            "system_prompt": ["41", 0],
        }
        if desc["mode"] == "i2i":
            prefix = "images.image_"
            slots = sorted(
                [k for k in holder["inputs"] if k.startswith(prefix) and k[len(prefix):].isdigit()],
                key=lambda k: int(k[len(prefix):]),
            )
            for i, slot in enumerate(slots, start=1):
                link = holder["inputs"][slot]
                if isinstance(link, list) and link:
                    tg_inputs[f"images.image{i}"] = list(link)
            if "images.image1" not in tg_inputs:
                raise LazyComfyError("invalid_request", "Prompt enhancement needs at least one source image")
        out["42"] = {"class_type": "TextGenerateV2", "inputs": tg_inputs}
        out["43"] = {"class_type": "JsonExtractString", "inputs": {
            "json_string": ["42", 0],
            "key": "expanded_caption",
        }}
        holder["inputs"]["prompt"] = ["43", 0]
    # ---- Prompt enhancer (optional TextGenerate + PE text encoder) ----
    # Mirrors the official templates: the raw prompt goes through
    # TextGenerate first, whose output feeds the encode node. Node ids
    # 40-43 are reserved for the injected chain (templates use 1-32, LoRAs 90+).
    # Qwen 2.1 uses its Qwen3.5 PE file + TextEncodeQwenImage21 ("prompt");
    # Flux 3 Klein uses the prompt upsampler (type "flux3") + CLIPTextEncode
    # ("text").
    if params.get("enhance") and (desc["model_id"].startswith("qwen_image_2_1") or desc["model_id"] == "flux_3_klein"):
        is_flux3 = desc["model_id"] == "flux_3_klein"
        model = get_model(desc["model_id"])
        pe_file = ((model or {}).get("pe") or {}).get(desc["mode"])
        if not pe_file:
            raise LazyComfyError("invalid_request", f"Prompt enhancement is not available for {desc['model_id']} / {desc['mode']}")
        for nid in ("40", "41", "42", "43"):
            if nid in out:
                raise LazyComfyError("template_drift", f"Template {template_id} already uses reserved node id {nid}")
        out["40"] = {"class_type": "CLIPLoader", "inputs": {
            "clip_name": pe_file,
            "type": "flux3" if is_flux3 else ("qwen_image" if desc["mode"] == "i2i" else "stable_diffusion"),
            "device": "default",
        }}
        out["42"] = {"class_type": "PrimitiveStringMultiline", "inputs": {"value": _pe_system_prompt(desc["model_id"], desc["mode"])}}
        # NOTE: DynamicCombo inputs serialize as flat dotted keys ("sampling_mode"
        # selects the option, "sampling_mode.temperature" etc. carry the values);
        # a nested dict is dropped and execute() reports a missing argument.
        tg_inputs = {
            "clip": ["40", 0],
            "prompt": params["prompt"],
            "max_length": 3584 if is_flux3 else 1024,
            "sampling_mode": "on",
            "sampling_mode.temperature": 1.0,
            "sampling_mode.top_k": 1 if is_flux3 else 20,
            "sampling_mode.top_p": 0.95,
            "sampling_mode.min_p": 0.0,
            "sampling_mode.repetition_penalty": 1.05 if is_flux3 else 1.0,
            "sampling_mode.seed": 0,
            "sampling_mode.presence_penalty": 1.5 if desc["mode"] == "t2i" else 0.0,
            "thinking": False,
            "use_default_template": True,
            "mtp": "auto",
            "system_prompt": ["42", 0],
        }
        if desc["mode"] == "i2i":
            # Batch the same reference images wired into the encode holder
            # (Autogrow slots are 0-indexed image0.. on BatchImagesNode).
            # Qwen slots read from TextEncodeQwenImage21 node 4 ("images.image_N"),
            # Flux 3 slots from ReferenceMultiLatent node 17 ("images.imageN").
            src_id = "17" if is_flux3 else "4"
            prefix = "images.image" if is_flux3 else "images.image_"
            src_node = out.get(src_id)
            src_inputs = src_node.get("inputs") if isinstance(src_node, dict) else {}
            slots = sorted(
                [k for k in (src_inputs or {}) if k.startswith(prefix) and k[len(prefix):].isdigit()],
                key=lambda k: int(k[len(prefix):]),
            )
            batch_inputs = {}
            for i, slot in enumerate(slots):
                link = src_inputs[slot]
                if isinstance(link, list) and link:
                    batch_inputs[f"images.image{i}"] = list(link)
            if not batch_inputs:
                raise LazyComfyError("invalid_request", "Prompt enhancement needs at least one source image")
            out["41"] = {"class_type": "BatchImagesNode", "inputs": batch_inputs}
            tg_inputs["image"] = ["41", 0]
        out["43"] = {"class_type": "TextGenerate", "inputs": tg_inputs}
        enc_id, enc_class, enc_key = ("4", "CLIPTextEncode", "text") if is_flux3 else ("4", "TextEncodeQwenImage21", "prompt")
        encode_node = out.get(enc_id)
        if not isinstance(encode_node, dict) or encode_node.get("class_type") != enc_class or enc_key not in encode_node.get("inputs", {}):
            raise LazyComfyError("template_drift", f"Template {template_id} is missing {enc_class} node {enc_id} {enc_key} input")
        encode_node["inputs"][enc_key] = ["43", 0]
    if loras:
        unet_node = None
        unet_name = params.get("unet_file")
        for node_id, node in out.items():
            if node.get("class_type") == "UNETLoader" and (unet_name is None or node.get("inputs", {}).get("unet_name") == unet_name):
                unet_node = node_id
                break
        if unet_node is None:
            for node_id, node in out.items():
                if node.get("class_type") == "UNETLoader":
                    unet_node = node_id
                    break
        if unet_node is None:
            raise LazyComfyError("template_drift", f"Template {template_id} has no UNETLoader to attach the LoRA to")
        lora_ids = [str(90 + i) for i in range(len(loras))]
        prev = [unet_node, 0]
        last = None
        for i, lora in enumerate(loras):
            node_id = lora_ids[i]
            out[node_id] = {
                "class_type": "LoraLoaderModelOnly",
                "inputs": {
                    "model": prev,
                    "lora_name": lora["name"],
                    "strength_model": float(lora["strength"]),
                },
            }
            prev = [node_id, 0]
            last = node_id
        for node_id, node in out.items():
            if node_id in lora_ids or not isinstance(node, dict):
                continue
            inputs = node.get("inputs")
            if not isinstance(inputs, dict):
                continue
            for input_name, value in inputs.items():
                if isinstance(value, list) and len(value) > 0 and value[0] == unet_node:
                    inputs[input_name] = [last, 0]
    # Unique save prefix per run: ComfyUI reuses cached node outputs across
    # prompts with identical input signatures, so a fixed prefix lets a rerun
    # "succeed" instantly while pointing at the previous run's file. A unique
    # prefix forces the save node to execute and write a fresh file.
    tag = f"{int(time.time())}_{random.randint(0, 0xFFFF):04x}"
    for node in out.values():
        if not isinstance(node, dict):
            continue
        if node.get("class_type") not in ("SaveImage", "SaveVideo"):
            continue
        inputs = node.get("inputs")
        if isinstance(inputs, dict) and isinstance(inputs.get("filename_prefix"), str):
            inputs["filename_prefix"] = f"{inputs['filename_prefix']}_{tag}"
    return out
