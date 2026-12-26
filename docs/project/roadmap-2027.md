# Celestia roadmap 2027 (proposal)

Status: **approved by the owner, 2026-12-25.** The exam windows in §7 are placeholders until the owner
sends the real dates. [`roadmap.md`](roadmap.md) is pointed here in task M0-10.
Research and sources: [`ai-landscape.md`](ai-landscape.md).

Revision 2 (2026-12-25, owner's requests):
- adds M0.5 (UIA spike + journal v0) and the v0 go/no-go gate (G1)
- fixes direction A's example to match what M3/M4 test
- adds the journal threat model (§6)
- corrects the competitor picture (Off Grid AI Desktop Pro)
- rebuilds the calendar (§7)

Revision 3 (2026-12-26, owner's requests):
- adds small screen-reading fixes after M0 (§5)
- adds remote Ollama support and screen questions in the tool-call eval to M1
- adds model-requested screenshots after M2

None of these are in the §5 week estimates or the §7 calendar yet.

Planning assumptions: one developer, 5–8 h/week (estimates use ~6 h = one "week"); RTX 4090 24 GB,
with a working 12 GB profile for every feature; English first, Turkish only where cheap; GitHub
Issues only. The baseline is the Nov 2026 re-plan (PR #149, approved but unmerged), so its task IDs
(T01–T21, B0–B4) keep their meaning.

---

## 1. Decisions this plan changes

| # | Was | Now | Why |
|---|---|---|---|
| D10 | Distributable; T18 wizard is P0; 8–12 GB target | **Owner first**, tuned for 24 GB; a **12 GB profile must keep working**; T18 postponed | Owner's answer, 2026-12-25 |
| Turkish | Out of scope (2026-09-30) | **English first, Turkish where cheap.** Record Turkish eval numbers but don't gate on them. | Owner's answer, 2026-12-25. This overrides the brief's "Turkish counts equally". |
| D3 / "~7B" rule | "Chat model ~7B, no 14B+ resident" | **A VRAM budget rule** (§4): 12 GB profile ≤ 9 GB resident; 24 GB desk profile ≤ 20 GB resident; game mode ≤ 0.3 GB. Parameter count doesn't matter; the eval and the budget decide. | MoE models like Gemma 4 26B A4B (3.8B active, 16–19 GB) break the link between size and speed |
| D4 (mem0 + SQLite graph) | Locked | Kept. T16 also measures whether mem0 still earns its place. | mem0 2.x removed graph support and broke our reads once (`ai-landscape.md` §2.3) |
| Tracker | GitHub + Linear history | **GitHub only.** Linear-era CC IDs are retired; GitHub mirrors are triaged in §9. | Owner's answer |

---

## 2. Three directions

### A. "Where was I?" — memory of your PC that can put things back

- **Sentence a user would repeat:** "It remembers what I was working on and puts it all back with
  one click, and it doesn't record my screen."
- **The moment:** Tuesday 20:30, after two hours of gaming. "Celestia, where was I with the signals
  homework?" She answers: "Saturday 21:40: `lab4.pdf`, `filter_v3.m` in MATLAB, and the Overleaf
  report tab. When we talked then, you said you'd go with a 4th-order Butterworth. Reopen them?" One
  click, and the three windows are back. Game mode had given the GPU back the whole time.
  - **What each part rests on:**
    - Files, URLs and apps come from the journal (M3 test a).
    - The decision comes from your chat with Celestia during that session, linked to the episode
      (M3 test b).
    - Reopening is M4's test.
  - **Not promised:** the page number, scroll position, or decisions you never said to Celestia.
- **Why competitors can't (mostly):**
  - Screenpipe can find the moment but doesn't reopen anything.
  - ChatGPT's Computer History is macOS and cloud.
  - Copilot's local context needs a Copilot+ NPU, which this desktop doesn't have.
  - Agents like Atomic Agent and Hermes don't watch what you do.
  - **Off Grid AI Desktop Pro claims the closest thing** (screen memory, a day journal, approved
    Computer Use on Windows with NVIDIA). It's closed source, it OCRs the screen continuously, and
    nobody has tested it in public. Celestia's version differs in kind: open, metadata-first capture,
    memory you can inspect, approval per action.
- **Pillars:** Sees (UIA/window events), Remembers (episodes linked to the graph), Acts (reopen,
  previewed), Local (encrypted, nothing leaves).
- **What Celestia lacks:**
  - working recall on `main`
  - UIA reading (T10)
  - an event-driven activity journal with exclusions and encryption (T09, reshaped)
  - episode summarisation
  - a resume plan with an approval card (T08/B3 + T12, reshaped)
- **Strongest argument against:**
  - **Off Grid AI Desktop Pro already claims this,** for a one-time payment.
  - Screenpipe plus any MCP agent approximates it for a tinkerer.
  - Microsoft is moving Copilot's local context toward RTX GPUs (Aion), so the window may close in
    2027.
  - Any activity database is a Recall-style privacy liability if it leaks (§6).
  - **And you may simply not look at it.** That's why journal v0 comes first and the G1 gate checks
    whether you do, before anything is built on top.

### B. "Voice co-pilot, even mid-game"

- **Sentence:** "I hold a key and ask about what's on my screen, even in a game, and it never steals
  my GPU."
- **The moment:** mid-match, you hold the PTT key: "What does this item do, and what did I decide
  about builds last week?" The answer comes on CPU voice, from the screen plus memory, with zero VRAM
  taken from the game.
  - **Competitors:** Skydive is cloud and metered; game overlays don't remember you.
- **What Celestia lacks:**
  - CPU-only STT/TTS (Kokoro, Parakeet/Whisper on CPU)
  - barge-in (T06)
  - screen understanding without the GPU (UIA works for apps, **not for games**, which need a VLM)
- **Strongest argument against:** "Sees" in games needs a GPU vision model, which is exactly what
  game mode takes away. And Skydive already does voice-driven screen help faster.

### C. "The agent you can let loose"

- **Sentence:** "It does real things on my PC, but it shows me first, runs in a sandbox, and I can
  undo it."
- **The moment:** "Sort my Downloads: lecture PDFs into course folders, installers into a 'to delete'
  folder." She shows a diff of 41 moves, you approve, she runs it in an MXC container, and
  "Undo last plan" puts everything back.
  - **Competitors:** Atomic Agent has plan/approve modes but no undo journal. Cowork is cloud.
- **What Celestia lacks:**
  - T08 approval channel
  - MXC integration
  - T12 plan + undo journal
  - good planning from a small model
- **Strongest argument against:** it's a feature race against funded, well-staffed agents (OpenClaw,
  Hermes, Atomic, Goose all ship approvals). Trust is a property, not a moment someone retells.
  Small local models plan poorly.

### Recommendation: **A, built on C's trust core, with B's game mode**

A needs all four pillars. The only competitor that claims it on this hardware, Off Grid AI Desktop
Pro, does it closed-source, with continuous screen OCR. Its actions (reopen a file, URL or app) are
low-risk and easy to preview. That fits the rule
that injection tests and approvals come before autonomy grows. It runs on 12 GB because UIA text
needs no VLM. It's a daily moment for a student who switches between courses, projects and games.

C isn't dropped. Its trust core (Rule-of-Two gate, approval card, MXC for PowerShell) is Milestone 2,
because A needs it. B's cheap half (game mode, CPU voice) lands in Milestones 1 and 5. Its expensive
half (seeing inside games) is not planned.

---

## 3. Adopt, don't build

| Need | Adopt | Instead of |
|---|---|---|
| Turn detection, barge-in, end-of-speech | **Smart Turn v3** (BSD-2) + Silero VAD | Hand-written VAD heuristics (T06, #73) |
| Local TTS fallback, game-mode voice | **Kokoro 82M** on CPU | Text-only fallback, or Edge |
| PowerShell containment | **MXC** `processcontainer` via `wxc-exec.exe` + JSON (GA) | Regex-only scoped checks |
| UIA tree reading | **`uiautomation` / `pywinauto`** libraries; study **Windows-MCP**'s tree walking | Writing our own COM wrapper. Don't adopt Windows-MCP whole: full system access, Python 3.14. |
| Screen history, for people who already run it | **Screenpipe** as an optional, read-only MCP source (later) | Re-implementing audio capture, OCR timelines and PII redaction |
| STT upgrade candidate | **Parakeet TDT 0.6B v3** (CC-BY-4.0), eval-gated against Whisper | — |

**Not adopted as a base:** OpenClaw, Hermes, Atomic Agent, Goose. Re-platforming onto any of them
would throw away Celestia's memory, security and shell layers, and none of them does the
recommended direction.

---

## 4. Models: the rule, the candidates, the decision test

**Rule (replaces "~7B"):** a profile defines which models may be resident and the VRAM they may use.

| Profile | Resident budget | Chat + vision candidates (one model if possible) | Background / idle |
|---|---|---|---|
| `desk-24` (default on this PC) | ≤ 20 GB incl. KV cache | `gemma4:26b` (MoE, 16–19 GB), `gemma4:12b`, `qwen3.5:9b` | `qwen3.5:4b` writer; `qwen3.8:27b` as idle-only judge (thinking low) |
| `laptop-12` | ≤ 9 GB | `gemma4:12b` (7.7–8 GB), `qwen3.5:9b` (6.6 GB), `qwen2.5:3b` (baseline) | `qwen3.5:4b` |
| `game` | ≤ 0.3 GB on GPU | none resident; STT + TTS on CPU | paused |

**Out:** `qwen4:35b-a3b` (37 GB at Q4). `qwen3.8:27b` isn't allowed as a resident chat model
(thinking on by default, ~8K usable context on 24 GB, reported).

**Decision test (D2, unchanged in spirit):**
- **Chat:** a candidate replaces the current chat model only if, at `--repeat 3`, all of these hold:
  - tool pass ≥ 0.90
  - clean negatives ≥ 12/12, with 0 red flags
  - extraction F1 ≥ 0.83 and consolidation ≥ 17/20 if it also takes the background role
  - it fits the profile budget at the context we actually use (`num_ctx` set explicitly)
- **Vision:** a candidate replaces the VLMs only if it scores ≥ `qwen2.5vl:7b` on the new vision gold
  set.
- **Turkish:** recorded, not gated.

---

## 5. Milestones (Dec 2026 → Sep 2027)

Rule from the brief: foundations first; model upgrades pass our evals; injection tests exist before
any feature gains autonomy; every milestone ends in something used daily.

| # | Milestone | Work weeks | Daily-use result |
|---|---|---|---|
| M0 | Land and verify | 3 | Memory works again; Celestia starts Ollama for you |
| M0.5 | UIA spike + journal v0 | ≤ 2 | A private list of which windows you used, and when |
| G1 | **Go/no-go on v0** after 2 weeks of use | — (calendar time, runs during M1) | — |
| M1 | Measure, right-size, game mode | 4 | Better chat + vision model; one-click game mode |
| M2 | Trust core | 5 | Approval card for risky actions; voice never leaves the PC |
| M3 | Journal v1: "Where was I?" (only if G1 = go) | 5 | Ask what you were doing; a daily recap card |
| M4 | Pick up where I left off | 4 | One approval reopens a past session |
| M5 | Voice that listens back (**first to cut**) | 3.5 | Interrupt her mid-sentence; faster turn-taking |
| | **Total** | **26.5** | About 37 calendar weeks with the time away and exam buffers (§7) |

M3 shrinks from 6 to 5 weeks because its spike and safeguards move into M0.5.

### M0 — Land and verify

- **Goal:** `main` matches reality, and the "Remembers" pillar works on a fresh install.
- **User-visible result:** the Memory page fills again and Celestia recalls last week's facts. If
  Ollama isn't running, she offers to start it or pull missing models.
- **Main files:** `skills/memory/store.py`, `requirements.txt`, the T15 files (`skills/memory/*`,
  `celestia_core/shell_chat.py`, `evals/consolidation_eval.py`), `celestia_core/` launch gate,
  `shell/src/` (B0), `.github/workflows/evals.yml`, `evals/README.md`.
- **Dependencies:** none.
- **Risk:** medium. T15 is ~4.6k lines and conflicts with B0's shell changes; the mem0 API may drift
  again.
- **Done when:**
  1. On `main`, a fact said in chat shows on the Memory page after the session ends, survives an app
     restart, and is recalled with provenance in a new session.
  2. With Ollama stopped, the launch gate offers to start it.
  3. All tests pass.
  4. Tool-call, extraction and consolidation evals run on CI against `main` at the new Ollama pin,
     with results in `evals/README.md`.
  5. No branch holds finished, unmerged work.
- **Tasks:** §11.

### After M0 — small fixes

Found in daily use. Each is one small PR; none blocks M0.5.

| | Problem | Fix |
|---|---|---|
| a | Asked "can you see my screen?", chat wrongly blames safe/armed mode. | Answer by pointing to the camera button or Ctrl+Alt+Space. |
| b | In-app capture photographs Celestia itself. | Hide Celestia's window before capturing. "Active window" means the window that had focus before Celestia. |
| c | Active-window capture is offset and cropped. | Check DPI scaling first (`skills/vision/capture.py`); the cause isn't confirmed. |
| d | `data/vision_history` is unencrypted. It keeps the last 20 captures with no age limit. | Add retention by age and a "delete all" button. |

### M0.5 — UIA coverage spike + journal v0 (max 2 weeks)

- **Goal:**
  - Learn what UI Automation actually gives in your real apps.
  - Start the cheapest possible journal, so you can find out whether you use it before anything is
    built on it.
- **What v0 is:**
  - It stores only **window title, process name and start/end time**.
  - It shows them as a **plain list** by day.
  - It is **never sent to a model.** No tool reads it, nothing injects it into context,
    consolidation and graph extraction can't read it, and nothing summarises it.
- **Safeguards ship before capture can be enabled:**
  - encryption at rest
  - exclusions
  - incognito
  - retention
  - "forget last hour" (plus "forget today" and "delete journal")
- `activity.journal.enabled` defaults to `false`. You turn it on after the safeguard tests pass.
- **User-visible result:** a Journal page (a plain, read-only list) with Pause, Forget last hour,
  Forget today and Delete journal buttons. Exclusions live in Settings. The tray shows when recording
  is on.
- **Main files:**
  - new `skills/activity/` (`journal_store.py`, `capture.py`, `exclusions.py`) and `scripts/uia_probe.py`
  - `celestia_core/incognito.py`, `celestia_core/platform/windows.py`
  - `celestia_core/shell_server.py` (`/journal` endpoints, token-guarded), `celestia_core/ui/tray.py`
  - `shell/src/pages/Journal.tsx`, `shell/src/pages/Settings.tsx`
  - `config.example.yaml`
  - new `docs/project/uia-spike-2027.md` (report)
- **Dependencies:** M0 (stable `main`). It does **not** need M2, because v0 never reaches a model or a
  tool.
- **Risk:** low–medium.
  - Window titles carry personal data (§6).
  - Foreground hooks must not slow the PC.
  - The spike may show weak UIA coverage. The direction survives on titles + process + recent files,
    but M3's design changes.
- **Done when:**
  1. The spike report lists your top 10 apps, each marked yes/partial/no for document title, file
     path, URL and readable text.
  2. Tests pass for:
     - encrypted rows (unreadable without the DPAPI-protected key)
     - an excluded process or title never writes a row
     - incognito writes zero rows
     - retention purge
     - forget last hour / today
     - delete journal (rotates the key)
     - titles are secret-scrubbed
  3. A test fails if journal text appears in any `ollama.chat` payload or tool schema.
  4. Capture averages < 1% CPU over an hour (Task Manager).
  5. A local open-day counter (dates only) exists for G1.
- **Tasks:** §11.

### G1 — Go/no-go on journal v0

Two weeks of real use after you enable capture (runs alongside M1).

- **Go** when both hold:
  1. The counter shows you opened the Journal page on **≥ 5 distinct days** out of the 14.
  2. You answer **yes** to "did it help?", backed by **≥ 3 written moments** where it did. Keep the
     notes local, never committed; the roadmap records only yes/no and the count.
- **No-go:** stop and revisit the direction **before M3**. M1 and M2 continue either way, since every
  direction needs them. The options to weigh are C (its trust core is already M2), B's cheap half,
  or a journal-free A that answers only from chat memory. Off Grid AI Desktop Pro is a fair
  comparison here if you're willing to try it.
- **Record the result:** add one line in this file (date, open-days, yes/no) and keep or delete the v0
  data as you choose.

### M1 — Measure, right-size, game mode

- **Goal:** pick models with data from the 4090 and give VRAM back on demand. Injection tests exist
  before any autonomy work.
- **User-visible result:**
  - One model handles chat and screenshots: faster, with no swap pause.
  - A **Game mode** toggle (tray, shell, hotkey; optional auto-on when another process holds the GPU,
    via `celestia_core/idle_probe.py`) unloads every Celestia model within seconds.
  - A profile switch in Settings: `desk-24` / `laptop-12` / `game`.
- **Remote Ollama** (Celestia on the laptop, Ollama on the main PC):
  - One host setting for every call. Today some calls use `llm.host` (mem0, preflight) and others use
    `OLLAMA_HOST` (vision, background memory passes, model unload).
  - GPU and idle checks (`celestia_core/gpu.py`, `celestia_core/idle_probe.py`) read the laptop, not
    the main PC. They must describe the machine that runs the models, or report "unknown".
  - A lost connection gives a clear message and recovers when the host is back. No hang, no lost chat
    turn.
- **Main files:** `evals/toolcall_eval.py`, `evals/extraction_eval.py`, new `evals/vision_eval.py` +
  `evals/vision_gold/` (25 screenshots of your own apps), new `evals/recall_eval.py` (T16-lite), new
  `evals/injection_eval.py` + `injection_gold.jsonl` (T03 v1), `celestia_core/gpu.py`, new
  `celestia_core/profiles.py`, `config.example.yaml`, `celestia_core/ui/tray.py`,
  `shell/src/pages/Settings.tsx`.
- **Dependencies:** M0 (Ollama upgrade, evals on `main`).
- **Risk:** medium. No candidate may beat `qwen2.5:3b` on clean negatives; Ollama upgrades can
  regress tool calling (watch #14745-style "tool call as text").
- **Done when:**
  1. A results table for every candidate in §4 (3 repeats, GPU) is in `evals/README.md`, and the
     chosen models meet the §4 decision test.
  2. The vision eval and T16-lite recall eval (≥ 30 questions) have baselines.
  3. The T03 v1 injection eval (≥ 30 cases: file, web, clipboard, OCR, memory) has a recorded
     baseline.
  4. Game mode drops Celestia's GPU memory to ≤ 0.3 GB within 10 s (measured with `nvidia-smi`).
  5. The `laptop-12` profile peaks at ≤ 10 GB during a chat + screenshot turn.
  6. With Ollama on another machine, every model call goes to the configured host (test), and dropping
     the connection mid-chat shows a clear error and keeps the session.
  7. The tool-call eval includes screen questions ("can you see my screen?", "what's on my screen?"),
     with a recorded baseline.

### M2 — Trust core

- **Goal:** the Rule of Two is enforced in code, before any feature acts on screen-derived context.
- **User-visible result:**
  - An **approval card** (B3) for any state-changing or outbound tool in a tainted turn, in any mode.
  - Inline tool lines (B2).
  - An armed-mode countdown, and typing "ARM" to arm (#37).
  - Voice falls back to Kokoro on CPU and never to Edge without opt-in. Game mode now has voice.
- **Main files:** `celestia_core/security.py`, `celestia_core/untrusted.py`, `skills/registry.py`
  (risk classes, #35), `skills/pc_control/tools.py`, new `celestia_core/approvals.py` +
  `POST /approvals/{id}` in `shell_server.py`, `shell/src/components/` (approval card, tool trail),
  `skills/tts/manager.py`, new `skills/tts/kokoro_backend.py`, `celestia_core/shell_read_hotkey.py`
  (wrap screen text), new `skills/pc_control/mxc.py` (spike), `personalities` base (T14).
- **Dependencies:** M1 (injection baseline).
- **Risk:** medium. MXC from Python is unproven (the spike may end in no-go; then document it and keep
  the regex gate). Too many approval prompts make the gate annoying; Allow once / Deny only (re-plan
  decision) keeps it simple.
- **Done when:**
  1. The injection eval shows **0 unapproved** state-changing or outbound tool executions across all
     cases, in all three modes.
  2. Armed mode reverts to scoped at its TTL (test with mocked time).
  3. With Orpheus killed, Kokoro speaks and a test shows no Edge call.
  4. Read-screen text arrives wrapped as untrusted (test).
  5. MXC spike result: a PowerShell write outside the workspace fails inside the container, or a
     written no-go.

### After M2 — the model can ask for a screenshot

- The model may request a screenshot when a question needs one. It never captures by itself.
- Every request shows M2's approval card, with **approval each time**: no "always allow", in any mode.
- The screenshot's text is untrusted, like any other screen content.
- **Depends on:** M2's approval card, small fixes b and c above, and M1's screen questions in the
  tool-call eval.

### M3 — Journal v1: "Where was I?" (only if G1 = go)

- **Goal:** turn v0's list into answers. This is the first time journal data reaches a model, so it
  comes after M2's gate and under T04's quarantine rules.
- **User-visible result:**
  - "What was I doing Saturday evening?" and "When did I last work on the signals report?" get answers
    with the files, URLs and apps involved.
  - "What did I decide about the filter?" gets the decision **if you said it to Celestia** during
    that session.
  - A **Today / Yesterday recap** card on the empty chat.
  - The read-screen hotkey uses UIA text first (T10), with the VLM as fallback.
- **What it adds to v0:**
  - file paths and URLs from UIA (where the spike showed them), and short UIA text excerpts
    (scrubbed, capped, `origin: screen`, wrapped untrusted)
  - idle-time grouping into episodes (`episodes.py`)
  - linking each episode to the chat turns and memories in its time range
  - a `journal_search` tool
- **Main files:** `skills/activity/` (`uia.py`, `episodes.py`, `tools.py`),
  `skills/memory/graph_store.py` (episode nodes), `skills/memory/store.py` (time-range lookup),
  `celestia_core/untrusted.py`, `skills/registry.py`, `shell_server.py`, `shell/src/pages/Journal.tsx`,
  `docs/planned-features/02-time-machine.md` (rewrite first).
- **Dependencies:** M0.5 + G1 = go; M2 (screen text is untrusted and gated).
- **Risk:** medium–high.
  - UIA coverage is known from the spike, but Electron, PDF viewers and MATLAB may stay "title only".
  - The more text is captured, the higher the stakes in §6.
- **Done when:**
  1. **(a) Where/what:** on 20 scripted sessions, "where was I / what was I doing" questions return
     the right files and URLs for ≥ 16/20.
  2. **(b) Decisions:** on 10 scripted sessions where a decision was stated in a Celestia chat during
     the episode, "what did I decide about X?" returns that decision *and* the episode's files for
     ≥ 8/10, with provenance pointing to the chat turn. Recalling what was *on screen* (page contents)
     is not tested and not promised.
  3. Capture still averages < 1% CPU over a working day.
  4. v0's safeguard tests still pass. Journal text appears in model context only inside untrusted
     wrapping (test). Every resume or tool call in a journal-tainted turn needs approval (M2 gate).

### M4 — Pick up where I left off

- **Goal:** turn an episode into a previewed, approved, audited resume. This is the first new
  autonomy, and it lands only after M2's gate.
- **User-visible result:**
  - "Pick up the signals homework" (typed or by voice) shows a card listing what will open; one
    approval reopens it.
  - "Close that again" closes what the plan opened, where Windows allows.
  - An optional morning card (T17-lite) built from to-dos plus yesterday's last episodes.
- **Main files:** new `skills/activity/resume.py` (plan builder → `open_path` / `open_url` / app
  launch through the existing gate), `celestia_core/approvals.py`, `skills/briefing/tools.py`,
  `skills/todos/`, shell approval card, `celestia_core/shell_ptt.py` (voice trigger).
- **Dependencies:** M2 and M3.
- **Risk:** medium. Restoring exact state (scroll position, PDF page) is often impossible, so promise
  "reopen", not "restore".
- **Done when:**
  1. On 10 recorded episodes, resume opens ≥ 90% of the expected items and nothing unexpected.
  2. 0 actions run without approval (audit log check).
  3. p50 from request to all items open is < 15 s on `desk-24`.

### M5 — Voice that listens back

- **Goal:** natural turn-taking without full duplex.
- **User-visible result:**
  - Talk over her and she stops.
  - She ends your turn when you stop speaking, without waiting for key release (#73).
  - The overlay shows a speaking state (Orbit A3).
- **Main files:** `skills/tts/queue.py`, `skills/stt/engine.py`, `celestia_core/shell_ptt.py`,
  `celestia_core/stream_cancel.py`, new `skills/stt/turn.py` (Smart Turn v3 + Silero),
  `evals/stt_eval.py` (30 of your own clips), `shell/src/pages/Overlay.tsx`.
- **Dependencies:** M2 (Kokoro), M1 (profiles).
- **Risk:** medium. Echo from speakers without headphones; v1 may require headphones or PTT-hold as
  the trigger.
- **Done when:**
  1. Barge-in stops playback within 300 ms in ≥ 19/20 trials.
  2. Self-trigger from her own voice is ≤ 1 per 10 minutes of playback.
  3. End-of-speech latency p50 is ≤ 600 ms.
  4. STT WER on your clips is ≤ the current model's (Parakeet adopted only if it wins).

---

## 6. Journal threat model

What the journal holds:
- **v0:** window titles, process names and times. Titles are more sensitive than they look: email
  subjects, document and chat names, page titles, sometimes search terms and URLs.
- **M3 adds:** UIA text excerpts, file paths, URLs and episode summaries.

Treat the whole journal as **high-sensitivity personal data**. Lesson from Recall: people objected to
the concept, not only the bugs, so keep the data small and the off-switches obvious.

| # | Threat | Mitigation | Residual risk |
|---|---|---|---|
| 1 | Disk access while the PC is off (stolen drive, another OS) | Rows encrypted (AES-GCM, `cryptography`); key wrapped with DPAPI (CurrentUser); **BitLocker on the system drive** recommended (Windows 11 Pro has it) | Low with BitLocker |
| 2 | Another Windows account on this PC | DPAPI CurrentUser + data folder under your profile | Low; an administrator can still get in |
| 3 | **Malware running as you** | **DPAPI doesn't help here.** Any process in your session can call `CryptUnprotectData` and decrypt the journal, read Celestia's API token and call `/journal`, or just watch your screen itself. The only real mitigation is having less to steal: titles only in v0, 14-day retention by default, exclusions, forget buttons, no plaintext export, no titles in logs. **Delete journal** wipes rows and rotates the key. | **High, accepted.** A journal makes an infostealer's haul richer (two weeks of activity). If you suspect compromise: delete the journal first, then clean the PC. |
| 4 | Malware as administrator or SYSTEM | None | Out of scope |
| 5 | Other local processes or web pages calling Celestia's API | `127.0.0.1` only, token on every `/journal` route, Origin check (verify in M0.5-3) | Same-user processes can read the token (= #3) |
| 6 | **Prompt injection through titles** (web page titles, file names, chat names are attacker-controlled) | v0 never reaches a model (test). M3: `origin: screen`, untrusted wrapping, T04 quarantine, and the M2 approval gate on any action in a tainted turn | Low in v0; medium in M3, bounded by the approval gate |
| 7 | Secrets in titles (reset links, tokens in URLs, one-time codes) | `scrub_secrets` before storage. Default exclusions: password managers, banking, private/InPrivate browser windows, Windows Security and credential prompts. Exclusions are editable. | Medium; scrubbing is pattern-based |
| 8 | Recovery of "forgotten" rows | SQLite `secure_delete` + `VACUUM` after forget/purge; key rotation on delete journal | Low |
| 9 | Backups and sync (OneDrive known folders, File History) | Only ciphertext reaches backups; the DPAPI key is bound to your account; warn if the data folder sits inside a synced folder | Low |
| 10 | Shoulder-surfing, screen sharing | Journal page never opens by default; no titles in toasts, the overlay or the tray | Low |
| 11 | Logs, crash dumps, error reports | Never log titles or text; errors carry row IDs only | Low |
| 12 | Celestia's own memory pipeline absorbing the journal by accident | Separate database file; consolidation, graph extraction and tools have no read path in v0 (test) | Low |

## 7. Calendar

Assumptions (replace with real dates when you have them):
- ~6 h/week.
- **Away Jan 11–26**: 0 h.
- **Exam windows are guesses**: midterms Apr 5–18 and finals Jun 7–27, typical for a spring semester.
- Buffer rule: an exam week = 0 h; the week after = half.
- No exams assumed between Jan 27 and Apr 4.

| Dates (2026–27) | Work | Notes |
|---|---|---|
| Dec 26 – Jan 10 | **M0-1 recall fix, M0-2 round-trip check — nothing else** | Leaves `main` with working memory before you leave |
| Jan 11 – Jan 26 | Away | 0 h |
| Jan 27 – Feb 21 | Rest of M0 (M0-3–M0-10) | Includes a half-week re-entry buffer |
| Feb 22 – Mar 7 | **M0.5** spike + journal v0 | You enable capture at the end |
| Mar 8 – Mar 21 | v0 in daily use (G1 window) | Runs in parallel with M1 |
| Mar 8 – Apr 4 | **M1** | |
| ~Mar 22 | **G1 go/no-go** | Decide before M3 starts |
| Apr 5 – Apr 18 | Midterms (assumed) | 0 h |
| Apr 19 – May 30 | **M2** | Apr 19–25 at half pace |
| May 31 – Jun 6 | M3, week 1 (rewrite brief 02, UIA text capture) | Only if G1 = go |
| Jun 7 – Jun 27 | Finals (assumed) | 0 h |
| Jun 28 – Jul 25 | Rest of M3 | Jun 28 – Jul 4 at half pace |
| Jul 26 – Aug 22 | **M4** | |
| Aug 23 – Sep 15 | **M5** | **First cut.** If M4 isn't done by Aug 22, M5 leaves this plan |

**What this means:**
- At the six-month mark (late June), M0, M0.5, G1, M1 and M2 are done and M3 has started.
- M3 and M4 land in the summer.
- **If time runs short anywhere, M5 is cut first**, then M4's morning card, then M3's recap card.
  The where/what answers and resume itself are the last things to cut.
- Extra summer hours aren't assumed. If you have them, M5 comes back.

## 8. Dependencies at a glance

```
M0 ──► M0.5 ──► G1 (2 weeks of use) ──┐
  └──► M1 ──► M2 ─────────────────────┴──► M3 ──► M4
              └──────────────────────────────────────► M5 (first cut)
```

---

## 9. Triage of existing features, tasks and tickets

**Keep** = in this plan as is · **Change** = in this plan, reshaped · **Postpone** = after M5 ·
**Drop** = close or remove.

### Tasks (T01–T21) and shell (B0–B4, A1–A3)

| Item | Verdict | Where / reason |
|---|---|---|
| T01 evals on main | Done | — |
| T02 model re-baseline (#119) | Change | M1. GPU run, two profiles, new candidates, Ollama pin bump, Turkish recorded not gated |
| T03 injection eval (#120) | Keep | M1 v1, M2 adds screen/UIA cases |
| T04 memory poisoning | Done | Extended to `origin: screen` in M3 |
| T05 local voice (#122) | Keep | M2, with Kokoro (D12) |
| T06 barge-in (#123) | Change | M5, adopts Smart Turn v3 instead of a custom VAD |
| T07 graph transaction time (#124) | Postpone | The journal doesn't need "what did Celestia believe on date X" |
| T08 armed mode + Rule of Two (#125) | Keep | M2, the core of the plan |
| T09 time machine (#126) | Change | Becomes the activity journal: M0.5 v0 (titles/process/time, no model), then M3 (UIA text, episodes) if G1 = go. No screenshots. |
| T10 UIA first (#127) | Keep | Coverage spike in M0.5; read-only use in M3; clicking via UIA is postponed |
| T11 MCP hardening (#128) | Postpone | MCP stays off by default; nothing in M0–M5 needs it |
| T12 plan preview + undo (#129) | Change | M4 as the resume plan; the file-ops undo journal is postponed |
| T13 n8n optional (#130) | Keep | Standing rule |
| T14 companion safety (#131) | Keep | M2, small |
| T15 memory writer (#134) | Keep | M0, landed in four pieces |
| T16 recall eval (#143) | Keep | M1 (lite); M3 adds journal questions |
| T17 reminders + brief (#144) | Change | M4 morning card from to-dos + episodes; reminders/scheduler postponed |
| T18 wizard + model picker (#145) | Postpone | Audience is the owner first (D10 changed); M1's profiles cover the need |
| T19 MCP 2026-07-28 (#146) | Postpone | MCP off by default |
| T20 memory as MCP server (#147) | Postpone | Nice later; also how Screenpipe-style sharing would work |
| T21 SKILL.md (#148) | Drop | The skills-registry attack surface (ClawHub) isn't worth it for one user |
| B0 Console foundations (#138, PR #150) | Keep | M0 |
| B1 sidebar / status bar / rail (#139) | Postpone | Only the status pieces M1/M2 need (mode, game mode) ship there |
| B2 tool trail (#140) | Keep | M2 |
| B3 approval card (#141) | Keep | M2 |
| B4 command palette (#142) | Postpone | Polish |
| Orbit A1–A2 | Postpone | Polish |
| Orbit A3 voice stage | Change | M5, only the speaking state |

### Planned-feature briefs

| Brief | Verdict | Reason |
|---|---|---|
| 01 ambient proactivity | Postpone | Needs M3's journal; nudges come after resume works |
| 02 time machine | Change | Becomes M0.5 (v0) + M3; rewrite the brief before M3 |
| 03 local RAG | Postpone (doc RAG drop) | Document RAG is commodity (AnythingLLM, Jan); keep conversation search |
| 04 scoped autonomy | Change | M2 trust core + M4 resume; multi-step autonomy postponed |
| 05 macros | Postpone | After M4 |
| 06 affective continuity | Drop | Already folded into 12; no affect inference (D9) |
| 07 read-screen hotkey | Keep | Shipped; UIA-first in M3 |
| 08 privacy guardian | Change | Exclusions, scrubbing, retention and forget ship in M0.5 (before capture); the rest postponed |
| 09 adaptive compute | Drop | Dropped Nov 2026; profiles cover it |
| 10 temporal graph | Keep | Substrate; episodes link into it |
| 11 operating modes | Change | Shrinks to `desk-24` / `laptop-12` / `game` profiles (M1) |
| 12 adaptive user model | Postpone | After the journal gives real signal |

### Other open GitHub issues

| Issue | Verdict | Reason |
|---|---|---|
| #136 Ollama launch gate | Keep | M0 (PR #137) |
| #135 API for other apps | Postpone | T20 first, later |
| #99 / #96 / #95 epics 04 / 02 / 10 | Change / Change / Keep | Re-point to M2+M4, M3, substrate |
| #89 model switching from shell | Change | M1 profile switch; a free-form model picker is postponed |
| #73 (CC-86 M3b) silero-vad end-of-speech | Keep | M5 |
| #41 continuous conversation (duplex) | Drop | Full duplex doesn't fit beside an LLM; see "Not doing" |
| #37 PIN / type ARM | Change | Folded into T08 (M2) |
| #35 tool risk classes | Keep | M2, needed by the Rule-of-Two gate |
| #24 undo last PC action | Change | M4 "close what resume opened"; general undo postponed |
| #20 plugin MCP tools | Postpone | Duplicate of T11 |
| #19 model routing | Drop | One model per profile + game mode |

### Linear-era tickets named in the brief

| Ticket | Verdict | Reason |
|---|---|---|
| **CC-85** | Drop | No GitHub mirror and not found in the repo. Linear is retired; re-file on GitHub if it still matters. |
| **CC-99** (#54, closed as not planned) | Drop | Its backend half exists (`/activity/stream`, `celestia_core/shell_server.py:483`). M3's journal UI replaces the "Activity panel" idea. |
| **CC-103** (#58, closed as not planned) | Drop | Depends on the never-built `habit` kind (CC-102). M3 episodes plus the `[Time]` note give time-aware context more directly. |
| **CC-105** (#60, closed as not planned) | Drop | A personality switcher is chatbot parity and touches no pillar. |

---

## 10. "Not doing" (this cycle)

- Sending journal v0 data to any model, tool or memory pipeline. That starts only in M3, after G1 and M2.
- Timer-based screenshots, continuous screen video or screen OCR, or meeting/audio recording (D7). Screenpipe and
  Skydive own that.
- Pixel-level "click anywhere" or general multi-step autonomy beyond resume and approved single
  actions.
- Seeing inside games (needs GPU vision while game mode has the GPU).
- Full-duplex speech-to-speech models (#41).
- Inbound chat-app bridges (Telegram, Discord, WhatsApp).
- A skills marketplace or `SKILL.md` loading (T21).
- Any resident model over the profile budget, including `qwen4:35b-a3b`.
- Windows ODR integration (needs an Insider build and MSIX packaging) and Copilot+/NPU or Aion
  features. Watch only.
- Installer, first-run wizard, distribution (T18).
- A Turkish voice pipeline. Turkish eval numbers are recorded only.
- Document RAG (brief 03 beyond conversation search).
- Personality switcher, emotion inference, habit learning (CC-100…105).
- Linux port; new n8n features; model routing (#19); adaptive compute (09).
- Any silent cloud fallback.
- Re-platforming onto OpenClaw, Hermes, Atomic Agent or Goose.

---

## 11. Milestones 0 and 0.5, broken into one-session tasks

Each task is one Claude Code session and one PR, with `Closes #N` where an issue exists. Order
matters where noted.

| # | Task | Done when |
|---|---|---|
| M0-1 | **Land the recall fix.** Rebase `fix/mem0-timestamp-readback` on `main`, open a PR, keep `mem0ai>=2.2,<3`, run tests. | PR merged. On real data, the Memory page lists entries and a chat turn shows memory provenance. |
| M0-2 | **Memory round-trip check.** Add `evals/recall_smoke.py`: real mem0 + Chroma + Ollama in a temp data dir; add → new process → search → expect hit. Document it in `evals/README.md`. | Passes locally; fails if M0-1 is reverted. |
| M0-3 | **Land the launch gate (PR #137).** Rebase on `main`, resolve conflicts, run tests, check manually with Ollama stopped. | PR merged; Closes #136. |
| M0-4 | **Land B0 (PR #150).** Decide on the uncommitted `shell/src-tauri/Cargo.toml` change, rebase, `npm run build`, open the shell once. | PR merged; Closes #138. |
| M0-5 | **T15 piece 1: evals only.** Bring `evals/consolidation_eval.py`, its gold set, the summary eval and their unit tests to `main`. No behaviour change. | CI runs the consolidation eval on `main`; the legacy row reproduces ~7/20. |
| M0-6 | **T15 piece 2: writer + checkpoint cursor** behind `memory.writer.enabled: false`. Crash-safe `consolidated_through` cursor. | Tests pass; with the flag on, the eval gives ≥ 17/20. |
| M0-7 | **T15 piece 3: rolling session summary** and archive/recall of trimmed messages. | Tests pass; a 70-message chat keeps earlier facts in context. |
| M0-8 | **T15 piece 4: saving notice, notes panel, graph on; flip the writer default on.** Include the dropped-connection fix (`5391c1c`). | Closes #134; a fact corrected in chat supersedes both its text entry and its graph edge in one pass. |
| M0-9 | **Eval infrastructure on the new Ollama.** Bump the Ollama pin in `evals.yml` to the current 0.40.x; re-run tool-call, extraction and consolidation on `main`; update the `evals/README.md` tables. (Owner upgrades local Ollama 0.35.1 first.) | Fresh numbers in the README; no regressions beyond ±2 sd. |
| M0-10 | **Docs catch-up (only after this plan is approved).** Merge PR #149 as the record, point `roadmap.md` at `roadmap-2027.md`, update CLAUDE.md's "Work plan" line. | `roadmap.md` and CLAUDE.md name this plan; no dangling links. |

Order: M0-1 → M0-2 first (everything else assumes memory works). M0-3, M0-4 and M0-5 can run in any
order. M0-6 → M0-7 → M0-8 are sequential. M0-9 runs after M0-8. M0-10 runs last, after approval.

**Calendar:** only M0-1 and M0-2 before Jan 11 (§7).

*ID change in revision 2:* M0's tasks were `M0.1`–`M0.10`. They're now `M0-1`–`M0-10`, so they don't
collide with milestone M0.5. The "M0.1 and M0.2" in the owner's request are M0-1 and M0-2.

### M0.5 tasks

| # | Task | Done when |
|---|---|---|
| M0.5-1 | **UIA coverage spike** (1–2 sessions). `scripts/uia_probe.py` (dev tool, not shipped; lazy-imports `uiautomation`). Run it over a normal day. On each foreground change it records **per process only** whether UIA yields a document title, file path, URL and readable text. It stores no titles or text. Write `docs/project/uia-spike-2027.md`. | Report lists your top 10 apps marked yes/partial/no per field, and says what M3 can rely on. |
| M0.5-2 | **Journal store with every safeguard, capture still off.** `skills/activity/journal_store.py`: separate SQLite file; titles AES-GCM-encrypted with a DPAPI-wrapped key; `secure_delete` on; `scrub_secrets` on titles; exclusions (process + title patterns, defaults per §6 #7); `incognito.is_on()` check; retention purge (default 14 days); forget last hour / today; delete journal (wipe + key rotation). `activity.journal.enabled: false` in `config.example.yaml`. | Tests for every safeguard listed in M0.5's "Done when" (2) pass. |
| M0.5-3 | **Capture + plain list UI.** `skills/activity/capture.py`: foreground and title-change events (`SetWinEventHook`, lazy import) → title, process, start/end. `GET /journal`, `POST /journal/forget`, `POST /journal/pause` (token + Origin check). `shell/src/pages/Journal.tsx`: list by day plus the buttons; exclusions in Settings; tray "recording" indicator; local open-day counter (dates only). A test asserts journal text never reaches `ollama.chat`, tool schemas, consolidation or graph extraction. | Capture < 1% CPU over an hour; the no-model test passes; you turn capture on. G1's two weeks start. |
