# Test checklist

Manual acceptance checklist. Run through in order on both localhost and a tunneled URL. Expected results are stated after each item.

## 0) Environment

- [ ] ComfyUI is the latest stable (>= 0.48.0); console shows the core nodes `Flux2Scheduler`, `CFGGuider`, `Ideogram4Scheduler`, `Ideogram46MagicPrompt`, `BasicGuider`, `DualModelGuider`, `EmptyFlux2LatentImage`, `EmptySD3LatentImage`, `ModelSamplingAuraFlow`, `ModelSamplingSD3`, `SkipLayerGuidanceDiTSimple`, `TextEncodeMOSSImageEdit`, `TextEncodeFibo2` at startup.
- [ ] All models' files are present in `models/diffusion_models/`, `models/text_encoders/`, `models/vae/` (and `models/loras/` for MOSS edit and optional LoRAs) — see `model-notes.md`.
- [ ] LazyComfy console log line appears at ComfyUI startup (package loaded).

## 1) Route & load

- [ ] `http://127.0.0.1:8188/lazycomfy` opens the LazyComfy UI.
- [ ] The page loads without the main ComfyUI canvas/UI being loaded first (no dependency).
- [ ] Initial transfer is well under 100 KB (DevTools network tab, first load, no cache).
- [ ] The page renders and is interactive on localhost.
- [ ] Refreshing the page restores the previous model/mode selections.

## 2) Model selection

- [ ] Exactly 9 model cards render: Z Image Turbo, Krea 2 Turbo, Flux 3 Klein, Ideogram 4.6, Qwen Image 2.1, Qwen Image 2.1 Turbo, MOSS Image, FIBO Image 2.0, FIBO Image 2.0 Edit Turbo.
- [ ] Selecting a model switches the controls to that model's preset (steps/cfg/resolution defaults).
- [ ] Selecting a model whose files are missing shows a clear "missing files" warning listing the missing paths.
- [ ] Switching models does not require a page reload.

## 3) Text-to-image, each model

- [ ] Z Image Turbo: prompt → Generate → progress bar fills → result renders in the gallery (1024x1024).
- [ ] Krea 2 Turbo: prompt → Generate → progress bar fills → result renders.
- [ ] Flux 3 Klein: prompt → Generate → 16-step run completes → result renders.
- [ ] Ideogram 4.6: prompt → Generate → result renders; scheduler uses 12 steps, mu 1.25, std 2.25, alpha 0.25, euler.
- [ ] Ideogram 4.6: Enhance prompt injects magic-prompt LoRA + `Ideogram46MagicPrompt`; conditioning uses CLIP without the LoRA; no extra base encoder or diffusion checkpoint.

## 4.1) Ideogram 4.6 image edit

- [ ] Source image plus up to four references; source is first and order matches Magic Prompt + ReferenceMultiLatent.
- [ ] Source + references are stretched to the 32 px grid with Lanczos; output keeps source dimensions.
- [ ] Conditioning receives reference latents without requiring Magic Prompt.
- [ ] Magic Prompt `images` receives originals in source/reference order and emits an edit instruction caption.
- [ ] Output runs `Ideogram46Snapback` with change_threshold 15, blur 8, feather 60, shade match on; Snapback reference is source only.
- [ ] Sampling remains 12-step euler, no CFG, mu 1.25, std 2.25, alpha 0.25; strength slider hidden.
- [ ] Describe only the change; say what must not move; one change per run.
- [ ] MOSS Image: prompt → Generate → 25-step run at CFG 2.5 (er_sde/simple) completes → result renders.
- [ ] MOSS Image: the Files menu lists SFT and Base unet variants; picking one changes Generate to use it.
- [ ] MOSS Image: no Enhance toggle is shown; the W4A8 file is the text encoder, not a prompt enhancer.
- [ ] FIBO Image 2.0: prompt → Generate → 30-step run at CFG 5.0 (euler/simple) completes → result renders.
- [ ] FIBO Image 2.0: a structured VGL JSON caption is accepted unchanged and produces a coherent image.
- [ ] FIBO Image 2.0 Edit Turbo: selecting the card offers only image-to-image (no T2I mode).
- [ ] Seed is applied: same seed + same prompt + same settings → identical output.
- [ ] Ctrl+Enter in the prompt textarea triggers generation.
- [ ] A negative prompt typed for Z Image Turbo / Krea 2 Turbo / Flux 3 Klein has no effect on output (ignored by design).

## 4) Image-to-image, each supported model

- [ ] Upload button works: choosing an image shows a preview thumbnail.
- [ ] Drag-and-drop a file onto the page: preview appears.
- [ ] Krea 2 Turbo i2i: result appears; denoise slider visibly changes output.
- [ ] Flux 3 Klein i2i: result appears; denoise controls strength.
- [ ] MOSS Image i2i: switching to Image to image loads 30 steps / CFG 4.0 / euler / normal and the recommended negative; output follows the input aspect ratio at ~1 MP.
- [ ] MOSS Image i2i: the edit LoRA is applied automatically; a second reference image produces a plausible multi-reference edit.
- [ ] MOSS Image i2i: with the edit LoRA absent, the page shows `Missing: Edit LoRA` and disables Generate.
- [ ] FIBO Image 2.0 i2i: switching to edit loads 50 steps / CFG 5.0 and the output follows the first image's aspect ratio.
- [ ] FIBO Image 2.0 i2i: leaving the negative empty keeps Bria's VGL negative; typing a negative replaces it.
- [ ] FIBO Image 2.0 Edit Turbo: 4-step edit completes; the strength slider is hidden.
- [ ] MOSS Image and FIBO cards hide the strength slider and force denoise 1.0.
- [ ] Batch control is hidden in i2i mode (i2i always processes one image); in t2i, batch 2 produces two images.
- [ ] Uploading an oversized or non-image file shows a clean error, not a crash.

## 5) Queue & cancel

- [ ] Submitting a second job while one runs queues it (queue count shown, second job executes after the first finishes).
- [ ] Cancel/interrupt during a run stops it; UI returns to idle; no result is shown for the interrupted job.
- [ ] After an interrupt, the page can immediately generate again (WebSocket still healthy).

## 6) Gallery & actions

- [ ] Completed jobs appear in the recent outputs gallery with the settings used.
- [ ] Open: `view` URL opens the output image in a new tab.
- [ ] Download: downloads the output file.
- [ ] Reuse: clicking reuse restores prompt/settings for that job.
- [ ] Send to img2img: loads the output image as the i2i input and switches to image-to-image mode.
- [ ] Copy prompt: copies the prompt text to the clipboard.
- [ ] Gallery persists across a page refresh (loaded from `/lazycomfy/api/history`).
- [ ] Outputs exist on disk under `output/lazycomfy/<slug>/`.

## 7) Errors

- [ ] Empty prompt → clear validation error, no submission.
- [ ] Out-of-range params (e.g. width below a model's minimum) → validation error listing the field.
- [ ] Generating with missing model files → `missing_model_files` error naming the file.
- [ ] Stopping/killing the ComfyUI backend and clicking Generate → "unreachable" error; page stays usable.
- [ ] A workflow that fails inside ComfyUI shows the node's `exception_message` (not a raw stack trace).

## 8) Tunnels

- [ ] `cloudflared tunnel --url http://127.0.0.1:8188` — page loads over HTTPS; generation and progress work end to end.
- [ ] If WebSocket fails (400/1006) under cloudflared, adding `--protocol http2` fixes it.
- [ ] Pinggy (`ssh -p 443 -R0:localhost:8188 a.pinggy.io`) — page loads; generation works.
- [ ] No 403 errors from rewritten Host headers (tunnel keeps its public hostname; nothing rewrites Host to localhost).
- [ ] Dropping the tunnel mid-generation: page shows a connection error and reconnects (WebSocket auto-retry) when the tunnel returns.

## 9) Mobile

- [ ] On a narrow viewport the layout stacks (controls above, results below) without horizontal overflow.
- [ ] Gallery images render in a responsive grid.
- [ ] Tap targets (generate, upload, gallery actions) are large enough to hit reliably.
- [ ] Generate + progress work on a mobile browser over the tunnel.

## 10) Performance

- [ ] DevTools shows a small number of requests on load (single HTML file, no external CDNs or font downloads).
- [ ] No long-poll or repeated polling loops when idle (progress is WebSocket-driven).
- [ ] Page is usable on a throttled connection (e.g. DevTools "Slow 4G").

## 11) Downloads & variants

- [ ] The download button (top bar) opens a **fixed window**: the page behind is locked (no scrolling), the catalog scrolls inside the panel only, and the header/footer stay put.
- [ ] Catalog is grouped by family with sizes and installed counts.
- [ ] No progress bar is visible anywhere until a download is triggered; the bar appears in the family section only while that family has an active download.
- [ ] Starting a download shows a per-family realtime bar (percentage + speed) and a per-item "x / y · z%" counter; with several files of the same family downloading in parallel the bar aggregates them.
- [ ] Speed readout is stable (smoothed), percentage never goes backwards, and a stalled connection does not hang the bar.
- [ ] Closing the modal keeps the download running and re-locks the page scroll when reopened; progress continues.
- [ ] On completion the row flips to "Installed ✓", the family installed-count increments, and the model card's "Missing" warning disappears without a page reload.
- [ ] Cancel stops a download, removes the `.part` file, and the row becomes re-downloadable.
- [ ] The Files menu under the model card lists all on-disk files for each kind; picking a variant changes Generate to use it.
- [ ] Picking a variant that is later deleted produces an `invalid_request` (400) instead of a ComfyUI submission.
- [ ] Ideogram 4.6 t2i offers an Enhance prompt toggle requiring `qwen3vl_8b_ideogram_4.6_magic_prompt_lora_bf16.safetensors` in `models/loras/`.
- [ ] Error path: unreachable mirror (e.g. `LAZYCOMFY_HUB_BASE` pointing nowhere) surfaces the HTTP error in the row and a toast.
- [ ] `smoke_test.py` passes (41 checks: catalog integrity, override validation, traversal guard, build_workflow overrides, split-count logic).

## 12) Storyline

- [ ] `/lazycomfy/storyline` loads from the top-bar storyboard icon and directly by URL.
- [ ] `/lazycomfy/app/storyline` appears in the Next.js nav and shares the same session state (`storyline` key), cast picker, progress stream, regenerate, and exports.
- [ ] No GGUF models: the page shows a clear Prompt Forge hint and the Generate button is disabled.
- [ ] Qwen3-VL Q4_K_M + `mmproj-F16.gguf` are listed; the projector can be selected explicitly and the auto-detect hint appears.
- [ ] All dropdowns use the themed custom-select menus with keyboard navigation, not native browser popups.
- [ ] Loading the model shows progress; a second page load reuses the running server without reloading weights.
- [ ] Changing context from 2048 to 16384 while the model is running restarts it with the larger context.
- [ ] Attaching 1–6 character sheets shows thumbnails, names, and editable tags; oversized and non-image files are rejected cleanly.
- [ ] The cast picker lists images from `input/` and `input/lazycomfy`, uses the themed dropdown, and loading one shows its thumbnail; ↻ refreshes the list.
- [ ] While pass 1 runs, the progress text shows live token count / tokens per second instead of staying on "Reading the sheets"; the cancel button stays visible until the stream ends.
- [ ] Duplicate names or duplicate tags are rejected by the backend with a readable error.
- [ ] **Intensity → Custom** reveals a textarea; typing notes and generating sends them to both passes; an empty custom field is refused in the UI and falls back to Suggestive on a direct API call.
- [ ] Generate without the adult box checked is refused in the UI; a direct API call without `adult_ack: true` also returns `invalid_request`.
- [ ] A 10-scene overview produces a bible with every character's tag and exactly 10 beats; progress streams through load → bible → scenes.
- [ ] Scene cards fill in order; the first card switches from "queued" to "writing…" to "ready".
- [ ] Generated scene prompts are 190+ words, contain every present character's `<imageN>` tag, and have no bullet lists or tag syntax.
- [ ] Cancel during the bible or a scene stops the stream and leaves the page usable.
- [ ] Regenerate one scene: the old prompt is replaced only after the rewrite completes; aborting restores the old prompt.
- [ ] Edit mode with a character on `<image1>` shows the collision warning; **Shift tags** moves cast tags, bible refs, and existing prompts to `<image2>`+.
- [ ] Edit prompts start with `Using <image1> as the base frame,` and contain a `Preserve` clause.
- [ ] Storyboard survives a browser reload; settings, bible, and prompts restore. Sheets larger than the ~4 MB budget ask to be reattached.
- [ ] Copy, Copy all, .txt, and .json produce the expected content.
- [ ] Mobile: cast cards, scene cards, and action buttons stack without horizontal overflow.
- [ ] Runtime inference on a real GPU: one 10-scene story completes end to end (not tested on the build machine).

## 13) Session memory across pages

- [ ] Type a prompt on Images, switch to Video and back within a second: the prompt, model, and LoRA stack are intact.
- [ ] Repeat for Video (input image, LoRA stack), Upscale (folder, tile settings, selected image), Custom (workflow, node edits, collapsed groups), Forge (model/projector/system prompt), and Storyline (overview, settings, cast sheets).
- [ ] Throttle to Slow 3G, edit a field immediately after the page appears, and switch away before the first config request finishes: the edit survives the round trip.
- [ ] Reload the tab (fresh load) on each page: the server copy restores, including Storyline base64 sheets.
- [ ] A Custom workflow loaded from a local file or paste restores after a reload even though the file is not on the server.
- [ ] Normal saves are not `keepalive`; only tab-close/hide flushes use it, and payloads over 60 KiB fall back to a regular POST.
- [ ] Stop the backend, edit a field, restart the backend: the save retries and lands once the server is back.
- [ ] Force a 4xx (e.g. an oversized payload) and confirm one toast appears instead of a retry loop.
- [ ] On the Turbo checkpoint the Turbo LoRA is not offered; a saved stack containing it is filtered on restore, and a direct API call that stacks it returns `invalid_request`.
- [ ] Turbo LoRA artifact isolation: with a LoRA loaded, KV cache Off and Sigma schedule BasicScheduler each change the output independently; record which toggle fixes the brush strokes.
