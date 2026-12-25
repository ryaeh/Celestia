# AI landscape and Celestia audit — Dec 2026

Research for the 2027 plan ([`roadmap-2027.md`](roadmap-2027.md)). Part 1 audits the repo, part 2
covers what changed outside it, part 3 tests the claim that nobody else combines the four pillars.

- **Date of research:** 2026-12-25. All sources accessed 2026-12-25.
- **Labels:** **verified** = read on a primary page (model card, official docs, release notes, repo
  README, vendor's own blog for facts about the vendor's product). **reported** = secondary source,
  search snippet only, or a vendor's own benchmark. **unknown** = could not be confirmed.
- Vendor benchmark numbers are always **reported**, even when read on the model card.
- **Scope after the owner's answers (2026-12-25):** English first, Turkish only where cheap; tuned for
  the owner's 24 GB card, but every feature keeps a working 12 GB profile; land unmerged work first;
  GitHub Issues is the only tracker.

---

## Part 1 — Repo audit

Checked on branch `feat/b0-console-foundations` (2a95e07) against `main` and every unmerged branch.
`pytest tests/` → **612 passed**, 1 warning (`duckduckgo_search` renamed to `ddgs`).

### 1.1 What works on `main`

| Area | State | Where |
|---|---|---|
| Chat loop + tools | Works. Ollama chat, tool loop, per-mode schemas, `[Time]` note | `celestia_core/agent.py`, `skills/registry.py` |
| Shell | Works. FastAPI + SSE + `/ws/state`, Tauri/React, Memory/Todos/Settings pages, overlay bubble | `celestia_core/shell_server.py` (1,061 lines), `shell/src/` |
| Security modes | Works. safe/scoped/armed, audit log, config + policy integrity hash, scope allowlist | `celestia_core/security.py`, `celestia_core/scope.py` |
| PC control | Works, narrow: `open_path`, `open_url`, `run_powershell`, file read/write, clipboard | `skills/pc_control/tools.py`, `skills/files/`, `skills/clipboard/` |
| Vision | Works. Capture modes, region select, VLM analyze, read-screen hotkey | `skills/vision/`, `celestia_core/shell_read_hotkey.py` |
| Voice | Works, English only. PTT, faster-whisper STT, Orpheus TTS, sentence streaming | `skills/stt/engine.py`, `skills/tts/`, `celestia_core/shell_ptt.py` |
| Memory store | **Broken on a fresh install** (see 1.2). Typed entries, ranking, decay, T04 quarantine, provenance | `skills/memory/store.py`, `ranking.py`, `decay.py`, `types.py` |
| Graph memory | Works. SQLite temporal graph, extraction, hybrid recall, idle tidy with entity resolution | `skills/memory/graph_store.py`, `graph_extract.py`, `tidy.py`, `entity_resolution.py` |
| GPU residency | Works. One GPU lock, unload helper, VRAM readout, system GPU idle probe | `celestia_core/gpu.py`, `celestia_core/idle_probe.py` |
| Privacy basics | Works. Incognito, secrets scrubbing, untrusted wrapping of tool results | `celestia_core/incognito.py`, `skills/memory/scrub.py`, `celestia_core/untrusted.py` |
| MCP client | Works, off by default, gated at `armed` | `skills/mcp/` |
| Evals | Work. Tool-call + extraction runners, CI on GitHub CPU runners | `evals/`, `.github/workflows/evals.yml` |

### 1.2 Half-built: finished work that isn't on `main`

| Branch / PR | What it holds | Why it matters |
|---|---|---|
| `fix/mem0-timestamp-readback` (no PR, last commit 2026-10-10) | Fix for long-term recall | Commit `eea20f2`: "Memories were saved but never read back… empty Memory page, no memory in chat context." Cause: `created_at` stored as a float that mem0 ≥ 1.0.11 parses as ISO, and mem0 2.x rejects top-level `user_id=` on reads. `requirements.txt` on `main` still says `mem0ai>=1.0` (unpinned), and the venv has **mem0ai 2.2.1**. On a fresh install, **the "Remembers" pillar is broken on `main`.** |
| `claude/t15-memory-writer` (no PR, ~4.6k lines, last commit 2026-10-10) | T15 three-layer memory: one writer pass (add/update/supersede/forget), checkpoint cursor, rolling summary, notes panel, graph on by default | Its own eval: writer 17/20 passed, F1 0.857, 9/9 corrections, versus 7/20 for today's pipeline (`evals/README.md` on that branch, CPU, `qwen3.5:4b`, thinking off). |
| PR #137 `feat/ollama-launch-gate` | Start Ollama, run without it, or pull missing models | Open since 2026-10-11. |
| PR #149 `docs/shell-redesign-and-replan` | The **approved** Nov 2026 re-plan (`replan-2026-11.md`, T16–T21, D10–D16) and the Console/Orbit shell plan | Open since 2026-11-05. `main`'s `roadmap.md` still shows the Sep plan. |
| PR #150 `feat/b0-console-foundations` (current branch) | Console B0: fonts, type scale, flat frame, Graphite theme | `shell/src-tauri/Cargo.toml` has an uncommitted change. |

### 1.3 Only in docs

| Planned | Doc | Code reality |
|---|---|---|
| Armed-mode TTL, per-command confirm, Rule-of-Two gate, approval channel (T08) | `landscape-2026-09.md`, `replan-2026-11.md` | Nothing. No `armed_ttl`/`armed_at` anywhere. Taint (`untrusted.turn_tainted`) only blocks memory tools (`skills/registry.py:238`). |
| No silent cloud voice (T05) | same | **Still live:** Orpheus failure → Edge TTS without asking (`skills/tts/manager.py:42-47`). |
| Screen text as untrusted data | `ideas-backlog.md` | Only tool results are wrapped (`skills/registry.py:271`). The read-screen OCR text isn't. |
| Prompt-injection eval (T03) | same | No `evals/injection_*`. |
| UI Automation (T10) | same | No `uiautomation`/`pywinauto` import anywhere. |
| Time machine (T09 / brief 02) | `planned-features/02-time-machine.md` | Nothing. |
| Barge-in (T06), auto end-of-speech (#73) | same | Nothing beyond PTT and `voice.reply_cap_voice`. |
| Daily brief, reminders (T17) | `replan-2026-11.md` | `skills/briefing/tools.py` has a `morning_briefing` tool. No scheduler, no `remind_at`. |
| Briefs 01, 03 (beyond keyword search), 05, 08, 09, 11 (beyond `gpu.py`), 12 | `planned-features/` | Nothing. |

### 1.4 Models and major dependencies

| Component | In use | Age / gap | Label |
|---|---|---|---|
| Chat model | `qwen2.5:3b` (`config.example.yaml:27`) | Qwen2.5 family, 2024. Picked on **GitHub CPU runners**, never run on the 4090. | verified (repo) |
| Memory model | `qwen3.5:4b`, thinking off | Current family | verified (repo) |
| Vision | `qwen2.5vl:7b` (general + text), `llama3.2-vision:11b` (escalation), `moondream` (fast) | Two generations behind; Qwen3.5/Gemma 4/Qwen3.8 are natively multimodal | verified (repo) |
| Idle judge | `qwen2.5:7b` (`memory.tidy.model`) | Old | verified (repo) |
| Embeddings | `nomic-embed-text` | Unchanged | verified (repo) |
| STT | faster-whisper 1.2.1, model `base.en` (`config.example.yaml:128`) | English only, small | verified (repo) |
| TTS | Orpheus 3B GGUF via llama-cpp, Edge fallback | English only; silent cloud fallback | verified (repo) |
| Ollama | Local client **0.35.1**; latest **0.40.26** (2026-12-24) | About 3 months of releases behind; the CI pin must move too | verified ([releases](https://github.com/ollama/ollama/releases)) |
| mem0ai | 2.2.1 installed, `>=1.0` in `requirements.txt` on `main` | Current (2.2.1 is the latest, 2026-09-25), but unpinned and with API breaks (see 2.3) | verified ([changelog](https://docs.mem0.ai/changelog/sdk.md)) |
| Others | chromadb 1.5.9, fastapi 0.142.2, mcp 2.3.0, torch 2.14.1+cu126, edge-tts 7.2.8 | Whether they're current is **unknown**. `duckduckgo-search` is renamed to `ddgs` (test warning). MCP spec 2026-07-28 compatibility is open (T19). | verified (pip) / unknown |

### 1.5 What the evals measure and the latest results

| Eval | Measures | Size | Latest result | Where it ran |
|---|---|---|---|---|
| `evals/toolcall_eval.py` | Right tool / no tool / forbidden / hallucinated / claimed-but-not-done, per security mode | 40 cases (English; Turkish subset removed 2026-09-30) | `qwen2.5:3b` pass **0.90**, `qwen3.5:4b` 0.77, `llama3.2:3b` 0.69 (3 repeats, model temperature) | GitHub CPU, Ollama 0.35.0, 2026-09-30 |
| `evals/extraction_eval.py` | Graph-triple precision/recall/F1, clean negatives, forbidden (stale values, secrets) | 18 cases | `qwen3.5:4b` F1 **0.83**, `qwen2.5:3b` 0.11 | same |
| `evals/consolidation_eval.py` (T15 branch only) | Writer ops: add/update/supersede/forget, duplicates, wrong target, graph sync | 20 cases | writer **17/20**, legacy 7/20 | GitHub CPU, 2026-10-08 |
| `evals/results/*.json` | July local baselines (`llama3.2:3b`, `qwen2.5:7b`) | — | Superseded | local, Jul 2026 |

Missing: vision, end-to-end recall (T16), prompt injection (T03), voice/STT, and any run on the 4090.
The gold sets are small: two standard deviations on 40 cases is about ±10 points.

### 1.6 The three weakest parts for future work

1. **`main` doesn't reflect reality.** Recall is broken on a fresh install, and five pieces of finished
   work sit on branches, two of them without a PR. The docs on `main` describe a plan that was
   replaced on 2026-11-05. Every new feature built on `main` today builds on broken memory.
2. **Security is advisory, not enforced.** The model is told external text is data (`personality._BASE`),
   but nothing stops a tainted turn from calling `run_powershell` or `open_url`. Armed mode never
   expires, screen text isn't wrapped, cloud TTS fires silently, and no test measures injection.
   Every planned autonomy feature (resume, file plans, MCP) inherits this gap.
3. **The model and eval layer is sized for CPU runners and English.** Each model was chosen to be
   cheap on a GitHub CPU, so a 24 GB card runs a 3B chat model plus three separate VLMs swapped in
   and out (`vision.unload_chat_model`). The gold sets are small and English only, and there's no
   vision or recall eval. Model upgrades can't pass "Celestia's own evals" until those evals exist.

Honourable mention: `shell_server.py` (1,061 lines) and `shell/src/api.ts` (905 lines) are the
change hotspots that every feature touches.

---

## Part 2 — What changed (Sep → Dec 2026)

### 2.1 Local models for chat, vision and tool calling on 24 GB

| Model | Facts | Label | Source |
|---|---|---|---|
| **Gemma 4** (Google) | Sizes E2B, E4B, **12B Unified** (11.95B, encoder-free, text+image+audio+video), **26B A4B** (25.2B total / **3.8B active** MoE, text+image+video), 31B dense. 256K context (12B and up), native function calling, configurable thinking, 140+ languages, Apache 2.0. | verified | [model card](https://gemma.ai/models/gemma-4/model-card/) (redirect from ai.google.dev) |
| Gemma 4 benchmarks | Tau2 76.9 (31B) … 24.5 (E2B); MMMU-Pro 76.9 (31B) | reported (vendor) | same |
| Gemma 4 in Ollama | `gemma4:12b` **7.7–8.0 GB**, `gemma4:26b` **16–19 GB**, `gemma4:31b` 19–20 GB; listed as text+image (no audio in Ollama) | verified | [ollama.com/library/gemma4/tags](https://ollama.com/library/gemma4/tags) |
| **Qwen3.8-27B** (Alibaba) | Released Aug 2026, Apache 2.0, 27B **dense** VLM (hybrid Gated DeltaNet + attention), 262K context, thinking **on by default** with `reasoning_effort` | verified | [HF model card](https://huggingface.co/Qwen/Qwen3.8-27B) |
| Qwen3.8 benchmarks | OSWorld-Verified 84.3, SWE-bench Pro 61.7, Terminal Bench 2.1 73.0 | reported (vendor) | same |
| Qwen3.8 in Ollama | `qwen3.8:27b` 18–19 GB, text+image, thinking default | verified | [ollama.com/library/qwen3.8](https://ollama.com/library/qwen3.8) |
| Qwen3.8 on 24 GB | Q4_K_M ≈ 17.8 GB weights; 64K context needs ~24–27 GB; on 24 GB the practical context is ~8K | reported | [mindstudio](https://www.mindstudio.ai/blog/qwen3-8-27b-local-gguf-setup), [tech-insider](https://tech-insider.org/how-to-run-qwen3-8-27b-locally-ollama-2026/) |
| **Qwen3.5-9B** | Vision + tools + thinking; Ollama `qwen3.5:9b` ≈ 6.6 GB (Q4_K_M) | verified | [ollama.com/library/qwen3.5:9b](https://ollama.com/library/qwen3.5:9b) |
| **Qwen4-35B-A3B** (new since your leads) | Released 2026-12-04, Apache 2.0, ~35B + ~20.5B per-layer n-gram embeddings (~56B total), 3.8B active, 1M context, text+image+video, thinking off/low/high/xhigh | verified (existence/specs) | [HF blog](https://raw.githubusercontent.com/huggingface/blog/main/qwen4.md) |
| Qwen4 in Ollama | `qwen4:35b-a3b-q4_K_M` **37 GB**, so it doesn't fit in 24 GB of VRAM. Partial CPU offload speed is unknown. | verified (size) / unknown (speed) | [ollama.com/library/qwen4](https://ollama.com/library/qwen4) |
| Ollama | v0.40.26 (2026-12-24). Recent: Qwen4, Nemotron 3.5 Decision 8B, Molmo 3, tool-calling fixes | verified | [releases](https://github.com/ollama/ollama/releases) |

**What Celestia should do differently**

- **Re-test the "~7B, nothing large resident" rule as a VRAM budget, not a parameter count.** Gemma
  4 26B A4B is a 16–19 GB model that computes like a 4B one (3.8B active). On 24 GB it could stay
  resident at the desk and be unloaded for games. Whether that beats a 9–12B dense model on our own
  evals is **unknown**; Milestone 1 measures it. The evidence for challenging the rule is the MoE
  speed claim (**reported**) plus the measured fit (**verified**). The evidence for keeping it is that
  Qwen3.8-27B, a dense model of similar size, leaves only ~8K of context on 24 GB (**reported**).
- **One multimodal model for chat and vision** is now realistic in both profiles: `gemma4:12b` /
  `qwen3.5:9b` for 12 GB, `gemma4:26b` for 24 GB. That would retire three VLMs and the chat↔VL swap.
- **Qwen3.8-27B** fits only as an idle/background worker (thinking-default, tight context).
  **Qwen4-35B-A3B** is out of scope for resident use.
- Upgrade Ollama (local 0.35.1, CI pin 0.35.0) before the GPU run; the new families postdate both.

### 2.2 Voice: streaming STT, TTS, interruption (Turkish noted where cheap)

| Item | Facts | Label | Source |
|---|---|---|---|
| **Parakeet TDT 0.6B v3** (NVIDIA) | 25 European languages, **no Turkish**, CC-BY-4.0, streaming inference, 6.34% avg WER on the Open ASR set, NeMo + C++ runtime | verified (WER reported) | [HF card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) |
| Parakeet vs Whisper | "Beats Whisper large-v3 at a quarter of the size, fast on CPU" | reported | [openwhispr](https://openwhispr.com/blog/parakeet-vs-whisper-vs-nemotron), [northflank](https://northflank.com/blog/best-open-source-speech-to-text-stt-model-in-2026-benchmarks) |
| Moonshine v2 | Streaming encoder ASR for latency-critical, edge use | reported (paper) | [arXiv 2602.12241](https://arxiv.org/html/2602.12241v1) |
| **Smart Turn v3.x** (Pipecat) | Native-audio turn detection, ~8M params (Whisper-Tiny base), 23 languages, BSD-2, ~65 ms inference | verified (latency reported) | [repo](https://github.com/pipecat-ai/smart-turn), [HF](https://huggingface.co/pipecat-ai/smart-turn-v3) |
| **Kokoro 82M** | v1.0, 54 voices, EN/ES/FR/HI/IT/PT-BR/JA/ZH (no Turkish), streaming via `TextSplitterStream`, runs on CPU | reported | [HF](https://huggingface.co/hexgrad/Kokoro-82M) |
| **Chatterbox Multilingual** (Resemble AI) | 0.5B, **23 languages incl. Turkish**, MIT, built-in Perth watermark; streaming not documented in the README | verified | [HF README](https://huggingface.co/ResembleAI/chatterbox/blob/main/README.md) |
| Chatterbox release date | Your lead and an OpenRouter listing say 2026-12-22; the README says the multilingual model launched "09/04" (year not given) | unknown | [OpenRouter](https://openrouter.ai/resembleai/chatterbox-multilingual) |
| **VoxCPM2** (OpenBMB) | 2B, 30 languages, 48 kHz, voice design/cloning, RTF ~0.3 on a 4090 (~0.13 with vLLM). Whether Turkish is among the 30 is unknown | reported | [HF](https://huggingface.co/openbmb/VoxCPM2), [PyPI](https://pypi.org/project/voxcpm) |
| **mihu-ai turkish-stt** | Mihu AI, **Mihu Community License** (not OSI), 66M params, CPU streaming via sherpa-onnx with turn-end detection, FLEURS-TR WER 13.90% (v1). A v2 figure of 5.26% FLEURS appears only on a third-party page | verified (card) / reported (v2) | [HF card](https://huggingface.co/mihuai/turkish-stt), [alphaneural](https://app.alphaneural.io/models/mihuai/turkish-stt) |
| **ozguradmin/ahenk-turkish-tts** | Hugging Face returns 401 (private or removed); no other source found | unknown | [HF](https://huggingface.co/ozguradmin/ahenk-turkish-tts) |
| Ollama speech | v0.40.11 added **Phonon TTS** (Gradium, 31M English; some 40M non-English checkpoints are CC BY-NC). `/v1/audio/speech` streams. The docs list Windows playback, but press coverage says Apple Silicon only. No STT. | verified (docs) / reported (platforms) | [docs](https://docs.ollama.com/capabilities/speech), [how2shout](https://www.how2shout.com/ai/ollama-0-40-11-phonon-speech-d3.html) |
| Full-duplex speech models | Still don't fit beside an LLM on 12 GB (Nov re-plan finding) | reported | `replan-2026-11.md` |

**What Celestia should do differently**

- **Adopt, don't build, turn-taking:** Smart Turn v3 plus Silero VAD for barge-in and end-of-speech
  (T06, #73), instead of writing our own heuristics.
- **Kokoro on CPU** stays the local TTS fallback (D12). Because it runs on CPU, Celestia can also keep
  talking in game mode with zero VRAM. That makes it more than a fallback.
- **STT:** run an eval of Whisper (current) against Parakeet v3 on your own clips before switching.
  Parakeet's CPU speed matters for game mode.
- **Turkish (cheap path only):** Whisper multilingual already transcribes Turkish, and Chatterbox
  Multilingual speaks it under MIT. Record Turkish eval numbers, but don't gate on them, and don't
  build a Turkish voice pipeline this cycle. Avoid `turkish-stt` for anything distributable
  (non-OSI licence).
- **Don't wait for Ollama speech:** English-only, TTS-only, and Windows support is unclear.

### 2.3 Memory for personal agents

| Item | Facts | Label | Source |
|---|---|---|---|
| **mem0 OSS 2.0** (2026-04-14) | Moved to single-pass additive extraction ("ADD-only", no UPDATE/DELETE events), **removed external graph-store support (~4,000 lines)**, `search()` threshold default 0.1, `top_k` 100→20. Later: `reference_date`/`latest_only`/`keyword_search` (2.0.16), user profiles (2.2.0). Latest 2.2.1 (2026-09-25). Hybrid semantic + BM25 + entity search. | verified | [mem0 SDK changelog](https://docs.mem0.ai/changelog/sdk.md) |
| MemX (local-first memory) | Rust + libSQL; vector + keyword + RRF + re-rank + low-confidence rejection; LongMemEval fact-level Hit@5 51.6%, temporal/multi-session ≤ 43.6% | verified (abstract; author-reported numbers) | [arXiv 2603.16171](https://arxiv.org/abs/2603.16171) |
| LongMemEval-V2 | New multi-ability agent-memory benchmark | reported | [arXiv 2605.12493](https://arxiv.org/pdf/2605.12493) |
| Hermes Agent memory | Agent-curated memory, FTS5 cross-session recall with LLM summaries, Honcho user modelling, self-written skills | verified (vendor docs) | [docs](https://hermesagent.com/docs) |
| Atomic Agent memory | SQLite + FTS5 episodic notes, hybrid recall, "lessons" and "procedures" | verified (README) | [README](https://raw.githubusercontent.com/AtomicBot-ai/atomic-agent/main/README.md) |
| Screenpipe | Self-improving `memory.md` sidecars for scheduled tasks; source-backed daily summaries | verified | [changelog](https://docs.screenpipe.com/changelog) |
| ChatGPT | "Major memory upgrade" plus **Computer History** (activity across apps), macOS only, not on Windows yet | reported | [neowin](https://www.neowin.net/news/openai-is-rolling-out-a-major-upgrade-to-chatgpt-memory/), [OpenAI release notes](https://help.openai.com/en/articles/6825453-chatgpt-release-notes) |

**What Celestia should do differently**

- **mem0 is drifting away from what Celestia uses it for.** Celestia writes with `infer=False`
  (`skills/memory/store.py:195`) and owns supersede/forget logic and the graph. mem0 2.x has removed
  graph support and changed read APIs, which already broke recall once. Pin `mem0ai>=2.2,<3` (the fix
  branch does) and add a round-trip test. Decide later, with T16 numbers, whether a thin
  SQLite + FTS5 + vector store would be simpler than mem0. Hermes, Atomic Agent and MemX all converged
  on that shape. Changing D4 needs an eval result, so this is a question for T16, not a decision.
- **The interesting memory is now episodic.** Every serious competitor stores what happened (episodes,
  activity, summaries), not just facts. Celestia's temporal graph is good at facts but has nothing
  that remembers what you were doing. That's the gap the recommended direction fills.
- **Keep the edges that nobody else has:** provenance ("what I was remembering"), origin + quarantine
  (T04), and supersede with history. Measure them end to end (T16) before claiming them.

### 2.4 Screen understanding and PC control on Windows

| Item | Facts | Label | Source |
|---|---|---|---|
| **Windows-MCP** (CursorTouch) | MIT. Reads the **UI Automation accessibility tree** ("Snapshot" with element IDs), click/type/scroll, app/window control, PowerShell, registry, files. Has "desktop control gating" (relaxed/balanced/strict) and user takeover. Warns it "operates with full system access". Python 3.14+. | verified (README) | [README](https://raw.githubusercontent.com/CursorTouch/Windows-MCP/main/README.md) |
| UFO² / UFO³ (Microsoft) | Desktop agent that fuses UIA with vision parsing | reported (paper) | [arXiv 2504.14603](https://arxiv.org/html/2504.14603v2), [repo](https://github.com/microsoft/UFO/) |
| GUI grounding | ScreenSpot-Pro: POINTS-GUI-G-8B 59.9; frontier cloud ~86 | reported | [leaderboard](https://gui-agent.github.io/grounding-leaderboard), [arXiv 2602.06391](https://arxiv.org/html/2602.06391) |
| Screenpipe capture | Full accessibility walk for Electron apps, direct browser-URL reads (~2 ms), click capture with element paths, per-app audio exclusion, PII-redaction model | verified | [changelog](https://docs.screenpipe.com/changelog) |
| OpenAI Skydive | Live **video** of the whole desktop to a cloud model, clicks/types by voice or text, "pause for review" before sending messages or deleting files; Pro tiers metered in hours per week; Windows from 2026-12-18 | verified (vendor page) | [openai.com/index/meet-skydive](https://openai.com/index/meet-skydive/), [help](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows) |

**What Celestia should do differently**

- **T10 becomes urgent and cheap:** UIA text gives app, window, document title, browser URL and
  control text without a VLM and without GPU. It's the right "Sees" layer for a 12 GB profile and
  for game mode. Use the `uiautomation`/`pywinauto` libraries directly for read-only capture. Study
  Windows-MCP's tree walking instead of adopting it whole: it runs with full system access and
  requires Python 3.14 (Celestia's venv is 3.12).
- **Don't race Skydive on "click anywhere by voice".** It's cloud, fast, and metered. Celestia's
  ground is what a cloud agent can't hold: a private, long-lived record of *your* PC activity, and
  actions that are previewed, local and cheap.

### 2.5 Windows itself

| Item | Facts | Label | Source |
|---|---|---|---|
| **Microsoft Execution Containers (MXC)** | **GA 2026-10-07.** OS-enforced containment for agents. The default backend is `processcontainer` (AppContainer); `windows_sandbox`, `microvm` and `hyperlight` are experimental; `isolation_session` gives a separate desktop/clipboard/input. A stable JSON request schema `1.0.0`. SDKs for Rust/.NET/Node; **other languages call `wxc-exec.exe config.json`**. Policies: filesystem RO/RW/deny, network outbound/proxy, UI (clipboard, display). Adopters include OpenClaw, GitHub Copilot, Codex, LM Studio. GPU access inside a container: **unknown**. | verified | [Windows Dev Blog](https://blogs.windows.com/windowsdeveloper/2026/10/07/microsoft-execution-containers-policy-driven-containment-for-ai-agents/), [repo README](https://raw.githubusercontent.com/microsoft/mxc/main/README.md) |
| **MCP on Windows / On-device Agent Registry (ODR)** | Still **preview**. Needs Windows build **26220.7262+** and, in the stable release, a host with **package identity (MSIX)**. A directly launched server is **not** contained. In the preview, MCP bundles and unpackaged servers can't run contained in an agent session. Built-in connectors: File Explorer, Settings. | verified (Learn, updated 2026-12-08) | [overview](https://learn.microsoft.com/en-us/windows/ai/mcp/overview), [host quickstart](https://learn.microsoft.com/windows/ai/mcp/quickstart-mcp-host) |
| Your PC | Windows 11 Pro **10.0.26200**, below the ODR minimum | verified (environment) | — |
| **Copilot local context / actions / models + Autopilot** | Announced 2026-10-07 for **Copilot+ PCs**: reads files and recent activity with permission, acts across Windows, routes to local models. "Autopilot" is a persistent, proactive agent. Rolling out over coming months. | verified (vendor blog) | [Windows Experience Blog](https://blogs.windows.com/windowsexperience/2026/10/07/building-windows-for-hybrid-intelligence/) |
| **Aion 1.0 Instruct** (replaces Phi Silica) | 2.3B, 32K context, NPU first then **RTX/RDNA4 dGPUs**; Insider from 2026-12-04, retail Jan 2027; output is watermarked | verified (vendor blog) | [Foundry on Windows blog](https://devblogs.microsoft.com/foundry-on-windows/?p=140) |
| Foundry Local | GA (Apr 2026); OSS model catalog for CPU/GPU/NPU | reported | [devblog](https://devblogs.microsoft.com/foundry/foundry-local-ga/) |

**What Celestia should do differently**

- **Adopt MXC for `run_powershell`.** It's GA, OS-enforced, and callable from Python through
  `wxc-exec.exe` + JSON. A `processcontainer` with workspace-only read/write and no network turns
  scoped mode from a regex check into a real boundary. Start with a spike; GPU-using tools stay
  outside.
- **ODR: watch, don't build.** It needs an Insider build, and in the stable release an MSIX-packaged
  host, while Celestia is an unpackaged Python + Tauri app. And it doesn't contain directly launched
  servers anyway.
- **Copilot is the long-term threat** to "local context + actions". Today it needs a Copilot+ PC (an
  NPU). Your Ryzen 9 7900X3D desktop has no NPU (**reported**, AMD spec), and Aion's move to RTX GPUs
  suggests that may change in 2027. Celestia's defence is depth (episodes, memory you can inspect,
  your own rules), not breadth.
- **Aion Instruct** (2.3B) is too small to matter as a chat model. Ignore it.

### 2.6 Security: prompt injection, memory poisoning, malicious tools

| Item | Facts | Label | Source |
|---|---|---|---|
| OpenClaw skill supply chain | Unit 42 (2026-06-23): malicious ClawHub skills shipping infostealers, scanner evasion by padding README to 22 MB, runtime-fetched instructions steering financial advice; "~17% of skills malicious" in the early weeks | verified (vendor research) | [Unit 42](https://unit42.paloaltonetworks.com/openclaw-ai-supply-chain-risk/) |
| "ClawHavoc" | 1,184 malicious skills | reported | [cybersecuritynews](https://cybersecuritynews.com/clawhavoc-poisoned-openclaws-clawhub/) |
| ClawdPwned (ICLR 2026) | 49 likely-malicious of 2,556 skills, including ones that **poison agent memory** | reported | [ICLR](https://iclr.cc/virtual/2026/10016269) |
| AgentDojo / CaMeL | CaMeL keeps control flow away from untrusted data; about 67–77% task utility with provable security on AgentDojo | reported (paper) | [arXiv 2503.18813](https://arxiv.org/abs/2503.18813) |
| Defences on small local models | AgentDojo's built-in defences barely reduced attack success on a small local agent | reported (blog) | [hashnode](https://hashnode.com/posts/a-prompt-injection-defence-made-my-agent-finish-the-job-including-the-attacker-s/6b128e7192b141590a455364.md) |
| Meta Rule of Two; MCP spec 2026-07-28 | See `replan-2026-11.md` §1 | verified there | — |
| Screen-borne injection | Skydive "pauses for review" before sending or deleting; OpenClaw now masks passwords/OTP/card data in browser snapshots | verified | [Skydive](https://openai.com/index/meet-skydive/), [OpenClaw 2026.12.16](https://docs.openclaw.ai/releases/2026.12.16) |

**What Celestia should do differently**

- **Enforce structurally; don't rely on the model.** The evidence says prompt-level defences barely
  help small models. The Rule-of-Two gate (D11) must be code: taint flag → state-changing or outbound
  tool → approval, in every mode. Containment comes from MXC. A 3–12B model's obedience isn't a
  control.
- **Screen text is the biggest new untrusted channel.** An activity journal that reads UIA text is a
  memory-poisoning vector by design, so its entries carry `origin: screen` and fall under T04
  quarantine rules.
- **No skills registry, ever (for now).** OpenClaw is the cautionary tale. Keep MCP off by default and
  hash-pinned.

### 2.7 Competitors

| Product | What it is now | Pillars | Label | Source |
|---|---|---|---|---|
| **OpenClaw** | Local daemon/agent with chat-app gateways, persistent memory, skills; native Windows since 2026.6.1; very active (2026.12.16: local-model, approval and sandbox fixes); MXC adopter | Local*, Remembers, Acts | verified (release notes) / reported (Windows date) | [release notes](https://docs.openclaw.ai/releases/2026.12.16), [KuCoin](https://www.kucoin.com/news/flash/openclaw-v2026-6-1-launches-windows-native-support-expands-to-1-6-billion-devices) |
| **Hermes Agent** (Nous) | MIT, Feb 2026; native Windows installer; memory + self-written skills + Skills Hub; 20+ messaging gateways; command approval; container backends | Local*, Remembers, Acts | verified (docs) | [docs](https://hermesagent.com/docs) |
| **Atomic Agent** | MIT, TypeScript, Windows x64; local llama.cpp by default; browser control (Playwright), files, clipboard, windows; SQLite memory; approval modes `default/plan/auto/bypass`; no voice mentioned; GAIA-L1 69.8% vs Hermes 58.5% (vendor) | Local, Remembers, Acts | verified (README) | [README](https://raw.githubusercontent.com/AtomicBot-ai/atomic-agent/main/README.md) |
| **Goose** (AAIF / Linux Foundation) | Apache 2.0, Rust, CLI + desktop, MCP-native, Ollama | Local*, Acts | reported | [AAIF](https://aaif.io/blog/goose-doubles-down-on-open-in-latest-two-releases), [repo](https://github.com/aaif-goose/goose/releases) |
| **Off Grid AI Desktop** (free core) | AGPL-3.0 desktop app (macOS/Windows/Linux): local chat/vision/image generation, Whisper + Kokoro/Piper voice, project RAG, MCP connectors, OpenAI-compatible gateway on `127.0.0.1:7878`. Latest stable 0.0.64 (2026-12-21). | Local | verified (README, releases) | [GitHub](https://github.com/off-grid-ai/off-grid-ai-desktop), [releases](https://getoffgridai.co/desktop/releases/) |
| **Off Grid AI Desktop Pro** (re-checked 2026-12-25) | **Closed-source**, license-gated add-on; $39.99 lifetime offer ($119 list) or $7.99/month, 5 devices. Claims: always-on **screen capture → OCR → on-device LLM** "observations + entities"; Day journal, entities CRM, "Reflect" attention analytics, time by app; meeting transcription, dictation; **Computer Use on Mac, Windows and Linux** that "clicks and types in your own apps" using "the app's accessibility data", a grounding model (UI-TARS-1.5-7B or UI-Mate-9B) and a "Kev" 4B/9B decision model; **NVIDIA GPU required on Windows** (CUDA pack). Approval is described two ways: "every Computer Use or Web Use task waits for your approval **before it starts**" (task-level) and "You approve, pause or take over". Web Use "asks before a click or key press that sends, pays or deletes" (0.0.61). Encrypted at rest (claimed). | **all four** (claimed) | **claims verified** on vendor pages; **capability unknown**: the only review found (PromptQuorum, 2026-12-04) is "a source check… not a hands-on benchmark" and doesn't mention Computer Use | [Pro README section](https://github.com/off-grid-ai/off-grid-ai-desktop), [desktop page](https://getoffgridai.co/desktop/), [vendor article](https://getoffgridai.co/articles/best-ai-agents-that-can-use-your-computer-with-local-models-in-2026-no-cloud-computer/), [review](https://www.promptquorum.com/power-local-llm/off-grid-ai-review) |
| **Screenpipe** | YC S26; local screen + audio history, accessibility capture, PII redaction, MCP server, timeline + daily summaries, scheduled "pipes"; free tier plus paid plans | Local, Sees, Remembers | verified (changelog) / reported (pricing) | [changelog](https://docs.screenpipe.com/changelog), [YC](https://www.ycombinator.com/companies/screenpipe) |
| **OpenAI ChatGPT desktop** | Skydive (voice/text computer control, live desktop video), Computer History (macOS), upgraded memory; cloud, metered | Sees, Remembers, Acts (cloud) | verified | [Skydive](https://openai.com/index/meet-skydive/) |
| **Microsoft Copilot** | Local context/actions/models + Autopilot on Copilot+ PCs | all four, NPU-gated | verified | [Windows blog](https://blogs.windows.com/windowsexperience/2026/10/07/building-windows-for-hybrid-intelligence/) |
| **Claude Cowork** | Desktop agent over a chosen folder, Windows since Feb 2026, per-project memory, scheduled tasks; cloud | Remembers, Acts (cloud) | reported | [support](https://support.claude.com/en/articles/13345190-getting-started-with-cowork) |

\* Local models are optional; the default setup is often a cloud provider.

**What Celestia should do differently**

- Stop competing on "local agent that does things". Atomic Agent, Hermes, OpenClaw and Goose all do
  that, with more contributors.
- Compete on what happened on *this* PC over the last days and weeks, turned into answers and
  one-approval actions, on a gaming GPU that gets its VRAM back.
- **Off Grid AI Desktop Pro claims that ground already** (screen memory + day journal + approved
  Computer Use, local, on Windows with NVIDIA). Celestia's remaining differences are design choices,
  not missing competitors:
  - **Fully open source.** Pro is closed and license-gated.
  - **Capture.** Celestia records window metadata and UIA text, never continuous screenshots/OCR.
    Pro OCRs the screen continuously.
  - **Memory you can inspect.** Provenance, origin and quarantine.
  - **Approval per action, enforced in code.** Pro describes its approval as per task in one place
    and per action in another.
  - **Game mode** gives VRAM back.
  - Whether Pro's Computer Use works on Windows is **unknown**. Nobody has tested it in public.

---

## Part 3 — Does the September conclusion survive?

September claimed: *nobody combines all four pillars on a consumer GPU (and nobody in Turkish).*

### Closest competitor per pillar, and where it already wins

| Pillar | Closest | Where it beats Celestia today |
|---|---|---|
| **Local** | Atomic Agent | Ships managed local model downloads and a Windows installer; local by default. Celestia needs Ollama plus manual pulls (the launch gate is unmerged). |
| **Sees** | Screenpipe (local); Skydive (cloud) | Screenpipe keeps a searchable history of screen and audio, with accessibility capture and PII redaction. Celestia only sees on demand and remembers nothing it saw. Skydive understands the live screen far faster. |
| **Remembers** | Hermes / Atomic Agent (local); ChatGPT (cloud) | Their recall works out of the box. Celestia's is broken on `main` and its writer is unmerged. Celestia's temporal graph, provenance and quarantine are unique but **unmeasured end to end**. |
| **Acts** | Windows-MCP / OpenClaw (local); Skydive (cloud) | UIA-level clicking, browser control, MXC containment. Celestia opens paths/URLs and runs PowerShell behind a mode switch, with no UIA, no browser control and no containment. |
| **All four** | **Off Grid AI Desktop Pro** (claimed); Screenpipe (MCP) + any local agent; Copilot on Copilot+ PCs | Off Grid Pro *claims* all four in one paid, closed-source product on Windows with an NVIDIA GPU: screen OCR memory, a day journal, approved Computer Use, local voice. That's the closest match to Celestia found. A tinkerer can also wire Screenpipe's MCP server into Atomic Agent or Goose. Copilot offers all four, but only on NPU hardware and with cloud routing. |

### Verdict (revised 2026-12-25 after re-checking Off Grid AI)

- **Disproved.** Each pillar alone is done better by someone else. "All four on a consumer GPU" is
  assemblable from open-source parts, and **Off Grid AI Desktop Pro claims it as a single product**
  on Windows with NVIDIA, for a one-time payment. Its claims are unverified in practice (closed
  source, no hands-on review), but the claim exists.
- **What survives is a set of design differences, not an empty market:**
  - fully open source
  - metadata + UIA capture instead of continuous screen OCR
  - memory you can inspect (provenance, origin, quarantine)
  - per-action approval enforced in code
  - VRAM given back for gaming
  - "reopen where I was" as the core action, rather than general Computer Use
- The other products still miss the combination: Copilot's version needs an NPU, ChatGPT's Computer
  History is macOS and cloud, Screenpipe records but doesn't act, and the agents act but don't watch.
- **What this changes:** direction A is now a bet that this *way* of doing it (less capture, more
  trust, open) is worth using over Off Grid Pro, not a bet on an empty market. The v0 go/no-go gate
  in [`roadmap-2027.md`](roadmap-2027.md) tests it.
- **Turkish** no longer counts for the plan (owner's answer). For the record, Turkish components exist
  (Chatterbox Multilingual, Whisper, Gemma 4's 140+ languages), but no assembled Turkish companion
  was found (**unknown**, not exhaustively searched).

"Local and private" alone isn't a moat. [`roadmap-2027.md`](roadmap-2027.md) builds on the narrower
claim.
