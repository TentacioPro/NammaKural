# OSS speech and audio components (29 Nov 2026)

Scope: blueprint layers D (audio front end), E (turn-taking and interruption), F (speech recognition), K (speech synthesis) and M (latency engineering). This file is generic. It has an eye on Indian languages (Tamil, code-mixed Tamil-English), but product choices go in the Z domain pack.

Method: stars, licence and last push come from `gh api repos/OWNER/REPO` on 29 Nov 2026. Model licences and language tags come from the Hugging Face model API (`huggingface.co/api/models/...`) and model cards. Code facts come from shallow clones in `D:\NammaKural\scratch\oss\` (paths are relative to each clone) or from `gh api .../contents/...`. No weights were downloaded. Nothing was installed or run. Latency numbers are the authors' claims, not our measurements.

Licence flags: **NC** = non-commercial weights. **Extra** = Apache/MIT text plus added conditions. **Gated** = Hugging Face login and click-through needed. "Code licence" and "weights licence" often differ. Check both.

## 1. Summary table

| Component | Layer | Stars | Code licence | Weights licence | Last push | Tamil | Streaming |
|---|---|---|---|---|---|---|---|
| snakers4/silero-vad | D/E | 10,791 | MIT | MIT | 2026-11-26 | Yes (language-agnostic, 6000+ langs in training) | Yes, 32 ms frames |
| TEN-framework/ten-vad | D/E | 2,322 | **Extra** (Apache-2.0 + Agora non-compete) | same | 2026-11-27 | Language-agnostic (not tested on Tamil) | Yes, 10/16 ms hops |
| pipecat-ai/smart-turn (v3.2) | E | 1,690 | BSD-2-Clause | BSD-2-Clause | 2026-11-09 | **No** (23 langs incl. Hindi, Bengali, Marathi) | Runs on each pause |
| livekit/agents turn detector | E | 15,400 | Apache-2.0 | **Extra** (LiveKit Model License) | 2026-11-29 | **No** (14 langs incl. Hindi) | Runs on each pause |
| TEN-framework/ten-turn-detection | E | 628 | **Extra** (no on-device, non-compete) | Apache-2.0 on HF | 2026-11-04 | **No** (en, zh) | Text, on each pause |
| xiph/rnnoise | D | 5,987 | BSD-3-Clause | bundled | 2025-02-22 | n/a | Yes, 10 ms frames, 48 kHz |
| Rikorose/DeepFilterNet | D | 5,130 | MIT or Apache-2.0 (dual) | same | 2026-11-06 | n/a | Yes, 48 kHz only |
| xiph/speexdsp | D | 749 | BSD-style (NOASSERTION) | n/a | 2026-11-23 | n/a | Yes (AEC, NS, AGC, resampler) |
| livekit/python-sdks `rtc.AudioProcessingModule` | D | 395 | Apache-2.0 | n/a | 2026-11-28 | n/a | Yes, 10 ms frames |
| xiongyihui/python-webrtc-audio-processing | D | 215 | none stated | n/a | 2025-05-07 | n/a | Yes (below 500 stars) |
| SYSTRAN/faster-whisper | F | 27,101 | MIT | MIT (Whisper) | 2026-11-25 | Yes (Whisper, weak) | No (batch); used under streamers |
| ufal/whisper_streaming | F | 3,680 | MIT | n/a | 2025-11-12 | Via Whisper | Yes (LocalAgreement-2). Superseded |
| ufal/SimulStreaming | F | 698 | MIT | n/a | 2026-11-24 | Via Whisper | Yes (AlignAtt) |
| collabora/WhisperLive | F | 4,367 | MIT | n/a | 2026-11-26 | Via Whisper | Yes (segment repeat counter) |
| QuentinFuxa/WhisperLiveKit | F | 11,307 | Apache-2.0 | n/a | 2026-11-23 | Via Whisper | Yes (SimulStreaming + LocalAgreement backends) |
| m-bain/whisperX | F | 26,182 | BSD-2-Clause | mixed | 2026-11-21 | Via Whisper; alignment model needed | No (batch, alignment, diarization) |
| k2-fsa/sherpa-onnx | D/E/F/K | 16,308 | Apache-2.0 | per model | 2026-11-29 | No native Tamil streaming model found | Yes (transducer/CTC, endpointing) |
| NVIDIA-NeMo/Speech (was NVIDIA/NeMo) | F/K | 18,796 | Apache-2.0 | per model (often CC-BY-4.0) | 2026-11-28 | Not in NVIDIA streaming models | Yes (cache-aware FastConformer) |
| AI4Bharat/IndicConformerASR | F | 108 | MIT | MIT; 600M multi is **Gated** | 2025-06-20 | **Yes** (22 langs) | Offline models (hybrid CTC/RNNT) |
| AI4Bharat/vistaar (IndicWhisper) | F/Q | 101 | MIT | MIT | 2025-06-08 | **Yes** (12 langs) | No (Whisper fine-tune) |
| bodhan-ai/indic-transcribe-core (HF only) | F | n/a (HF) | n/a | **Extra** (Indic Open Model License v1.0, API-hosting limits) | HF 2026-08-19 | **Yes**, code-mixed claimed | No (offline, 30-45 s) |
| facebookresearch/omnilingual-asr | F | 2,981 | NOASSERTION | check | 2025-12-30 | Yes (1600+ langs) | No (offline) |
| modelscope/FunASR, FunAudioLLM/SenseVoice | F | 21,160 / 9,837 | MIT | per model | 2026-11 | Not a target | Partly |
| AI4Bharat/Indic-TTS | K | 431 | MIT | checkpoints on GitHub release; check data terms | 2024-11-08 | **Yes** (13 langs) | No (FastPitch + HiFi-GAN, fast) |
| AI4Bharat/IndicF5 | K | 163 | none on GitHub | MIT on HF, **Gated** | 2025-09-24 | **Yes** (11 langs) | No (flow matching, needs reference clip) |
| ai4bharat/indic-parler-tts (HF, code in huggingface/parler-tts) | K | 5,599 (parler-tts) | Apache-2.0 | Apache-2.0, **Gated** | 2024-12-10 (code) | **Yes** (20+ langs incl. en) | Yes (ParlerTTSStreamer) |
| hexgrad/kokoro | K | 10,449 | Apache-2.0 | Apache-2.0 | 2025-08-06 | **No** (Hindi yes) | Sentence chunks |
| coqui-ai/TTS | K | 46,289 | MPL-2.0 | XTTS-v2: **NC** (CPML) | 2024-08-16 | No (XTTS); MMS voices **NC** | XTTS streams. Unmaintained |
| idiap/coqui-ai-TTS | K | 2,356 | MPL-2.0 | same as above | 2026-11-28 | same | Maintained fork |
| SWivid/F5-TTS | K | 15,680 | MIT | **NC** (CC-BY-NC-4.0) | 2026-11-26 | No | Chunked via server/Triton |
| resemble-ai/chatterbox | K | 28,190 | MIT | MIT (watermarked output) | 2026-11-04 | **No** (23 langs, Hindi yes) | Turbo/Nano for agents |
| QwenLM/Qwen3-TTS | K | 14,744 | Apache-2.0 | Apache-2.0 | 2026-03-17 | **No** (10 langs) | Yes, 97 ms first packet claimed |
| FunAudioLLM/CosyVoice | K | 24,555 | Apache-2.0 | Apache-2.0 | 2026-05-25 | Not a target | Yes (bidirectional streaming) |
| OHF-Voice/piper1-gpl (rhasspy/piper archived) | K | 6,447 | **GPL-3.0** | per voice | 2026-11-28 | Not verified | Fast CPU |
| KittenML/KittenTTS | K | 17,137 | Apache-2.0 | Apache-2.0 | 2026-11-19 | Not verified | Tiny CPU models |
| NVIDIA/NeMo-text-processing | K/F | 518 | Apache-2.0 | n/a (WFST grammars) | 2026-11-25 | **No** (TN: hi only for Indic; ITN: hi, hi_en, mr) | Deterministic |
| kyutai-labs/moshi | E/F/H/K | 11,615 | MIT/Apache-2.0 | CC-BY-4.0 | 2026-09-09 | **No** (English) | Full duplex |
| kyutai-labs/delayed-streams-modeling (Kyutai STT/TTS) | E/F/K | 3,057 | MIT/Apache-2.0 | STT CC-BY-4.0 | 2026-01-26 | **No** (en, fr) | Yes, semantic VAD |
| kyutai-labs/unmute | L | 1,562 | MIT | n/a | 2026-09-09 | No | Cascade wrapper |
| fixie-ai/ultravox | F/H | 4,588 | MIT | MIT (base LLM terms apply, e.g. Llama) | 2025-12-12 | **Yes** in v0.5 language tags | Audio in, streaming text out |
| OpenBMB/MiniCPM-o (repo now MiniCPM-V) | F/H/K | 27,210 | Apache-2.0 | check model licence | 2026-11-27 | Not a target | Full-duplex claims |
| QwenLM/Qwen3-Omni | F/H/K | 4,123 | Apache-2.0 | Apache-2.0 | 2026-04-23 | Not verified | Streaming speech out |

## 2. Layer D: audio front end

**Order of operations that the sources imply.** Resample to the model rate. Run AEC with the far-end (agent TTS) reference. Then NS and AGC. Then VAD. ASR models are trained on noisy speech, so heavy NS can raise WER. Keep NS optional per channel and A/B it.

### Silero VAD (snakers4/silero-vad)
- Role: frame-level speech probability. The default VAD in LiveKit, Pipecat, faster-whisper and whisper_streaming.
- Needs: about 2 MB model. Under 1 ms per 30+ ms chunk on one CPU thread (README). 8 kHz and 16 kHz only. 512-sample windows at 16 kHz.
- Defaults worth copying (`src/silero_vad/utils_vad.py`, `VADIterator`): `threshold=0.5`, hysteresis `neg_threshold = max(threshold - 0.15, 0.01)`, `min_silence_duration_ms=100`, `speech_pad_ms=30`. The left pad never reaches back past the previous segment end. Offline `get_speech_timestamps` adds `max_speech_duration_s` and splits at the last silence longer than `min_silence_at_max_speech=98` ms.
- Consumers override the defaults a lot. LiveKit silero plugin: `min_speech_duration=0.05`, `min_silence_duration=0.55`, `prefix_padding_duration=0.5`, `activation_threshold=0.5` (`livekit-plugins/livekit-plugins-silero/livekit/plugins/silero/vad.py`). Pipecat: `confidence=0.7`, `start_secs=0.2`, `stop_secs=0.2`, `min_volume=0.6` (`src/pipecat/audio/vad/vad_analyzer.py`). faster-whisper offline filter: `min_silence_duration_ms=2000`, `speech_pad_ms=400` (`faster_whisper/vad.py`).
- Evaluation: precision/recall and ROC-AUC against other VADs on several corpora (project wiki "Quality Metrics"). Browser port: ricky0123/vad (2,085 stars).

### TEN VAD (TEN-framework/ten-vad)
- Role: lower-latency VAD. Claims faster speech-to-silence transitions than Silero (Silero lags "several hundred milliseconds" per their figure) and lower RTF and library size.
- Needs: 16 kHz, hop 160 or 256 samples (10/16 ms). C library with Python, Go, Java, WASM bindings.
- Licence: Apache-2.0 **plus** conditions: you may not deploy it in a way that competes with Agora, and only for your own application and its direct end users (`LICENSE`). Fine for one product, risky for a platform you sell to other builders.
- Evaluation: precision-recall curves on a hand-labelled test set from LibriSpeech, GigaSpeech and DNS Challenge. The labelled test set is published in `testset/`. This is a good model for our own VAD test set.

### Noise suppression
- **RNNoise** (xiph/rnnoise): hybrid DSP plus small RNN. 48 kHz, 10 ms frames, tiny CPU cost. Last push Feb 2025. Paper: Valin, MMSP 2018. Good default for telephony-grade noise.
- **DeepFilterNet 3** (Rikorose/DeepFilterNet): full-band 48 kHz only, real-time on CPU, LADSPA/PipeWire plugin. Dual MIT/Apache. Adds STFT delay; the CLI has a padding option to compensate. Evaluation: DNS Challenge style objective metrics and perceptual tests in the papers.
- Both need resampling around a 16 kHz ASR path. Phone audio is 8 kHz, so check that NS helps before enabling it.

### Echo cancellation, AGC, high-pass
- **WebRTC APM via LiveKit** (`livekit-rtc/livekit/rtc/apm.py`): flags `echo_cancellation`, `noise_suppression`, `high_pass_filter`, `auto_gain_control`. Frames must be exactly 10 ms. Call `process_reverse_stream` with the agent's playback audio so AEC has a reference. This is the cleanest server-side APM binding found.
- **speexdsp**: classic AEC, preprocessor (NS/AGC/VAD) and a good resampler. BSD-style. Low cost, lower quality AEC than WebRTC AEC3.
- Browser and phone endpoints already apply AEC (`getUserMedia` echoCancellation, handset). Server AEC matters for SIP/PSTN legs and speakerphone. Without AEC, barge-in triggers on the agent's own voice.

## 3. Layer E: turn-taking and interruption

Pattern used by all three frameworks: VAD finds a pause, then a turn model decides "finished or not", then an endpointing delay is chosen from that decision.

### Pipecat Smart Turn v3.2 (pipecat-ai/smart-turn)
- Role: audio-native end-of-turn classifier. Whisper Tiny encoder plus linear head, about 8M parameters. 8 MB int8 CPU model, 32 MB fp32 GPU model.
- Languages: 23, including Hindi, Bengali and Marathi. **Not Tamil.**
- Latency: about 10 ms on some CPUs, under 100 ms on most cloud instances, about 65 ms on Pipecat Cloud (README).
- Defaults (`inference.py`, Pipecat `src/pipecat/audio/turn/smart_turn/base_smart_turn.py`): 16 kHz mono, up to 8 s of the current turn, zero-pad at the start, `probability > 0.5` = complete. Fallback silence `stop_secs=3`, `pre_speech_ms=500`, `max_duration_secs=8`. Re-run on the whole turn if speech resumes.
- Licence: BSD-2 for code, weights and data. Training and test sets are open (`pipecat-ai/smart-turn-data-v3.2-train/test`). This is the only fully open path to fine-tune a Tamil turn model.
- Evaluation: held-out test set accuracy per language. Open roadmap item: text conditioning for "user is reading a phone number or address" modes.

### LiveKit turn detector (livekit/agents)
- The plugin `livekit-plugins-turn-detector` is now **deprecated**. The replacement is `livekit.agents.inference.TurnDetector`, an audio end-of-turn detector (`livekit-agents/livekit/agents/inference/eot/`) with cloud inference and a local `turn-detector-v1-mini` fallback.
- The older text model on HF `livekit/turn-detector`: distilled from Qwen2.5-7B into a small Qwen2.5-0.5B-based model, int8 ONNX, under 500 MB RAM, CPU. Multilingual model covers 14 languages: en, es, fr, de, it, pt, nl, zh, ja, ko, id, tr, ru, hi. **Not Tamil.** Uses the last 6 turns and 128 tokens (`turn_detector/base.py`: `MAX_HISTORY_TURNS=6`, `MAX_HISTORY_TOKENS=128`).
- Key idea to copy: **per-language "unlikely" thresholds** (`inference/eot/languages.py`, `ThresholdOptions`). If the language has no threshold, the detector reports it as unsupported and the session falls back to VAD timing. New: a separate **backchannel threshold** (cloud only).
- Endpointing defaults (`livekit-agents/livekit/agents/voice/turn.py`): `min_delay=0.5` s, `max_delay=3.0` s, mode `fixed` or `dynamic` (EMA with `alpha=0.9`). Interruption: `min_duration=0.5` s, `min_words=0`, `false_interruption_timeout=2.0` s (resume speaking if the "interruption" produced no words), `mode` adaptive or vad. Audio EOT needs at least 200 ms VAD silence before it runs (`MIN_SILENCE_DURATION_MS=200`), and prediction timeout is 1.0 s.
- Licence: code Apache-2.0. Weights under the **LiveKit Model License** (Extra; read before use outside LiveKit).
- Evaluation: per-language true positive rate (about 99.3%) and true negative rate (85.1% Italian to 96.3% Hindi) on the HF card. Test set size is not published.

### TEN Turn Detection (TEN-framework/ten-turn-detection)
- Role: text classifier with three states: `finished`, `unfinished`, `wait` (user told the agent to stop or hold). Based on Qwen2.5-7B, so GPU class. English and Chinese only.
- Licence: Apache-2.0 **plus** no hosting on end-user devices and an Agora non-compete (`LICENSE`).
- Worth copying: the **`wait` state**. A Tamil caller saying "ஒரு நிமிஷம் / one minute" should hold the floor, not end the turn.
- Evaluation: per-class accuracy on a published bilingual test set (`finished.txt`, `unfinished.txt`, `wait.txt`).

### Others
- Kyutai STT 1B has a **semantic VAD** head inside the ASR model (en, fr).
- Small projects below 500 stars: SesameAILabs/turnbench (benchmark, 62), vogent/vogent-turn (55), latishab/turnsense (66). turnbench is worth reading as an evaluation design.

## 4. Layer F: speech recognition

### Whisper family
- **faster-whisper** (CTranslate2 Whisper): batch, not streaming. Worth copying from `faster_whisper/transcribe.py`: hallucination guards `compression_ratio_threshold=2.4`, `log_prob_threshold=-1.0`, `no_speech_threshold=0.6`, optional `hallucination_silence_threshold`, `condition_on_previous_text=True` (turn this off for short turns to stop loops), `vad_filter`, and a `hotwords` string (prompt-style biasing). Tamil is a Whisper language but Whisper WER on Tamil is high; use an Indic fine-tune.
- **whisper_streaming** (ufal): the reference for **LocalAgreement-2**. `HypothesisBuffer` in `whisper_online.py` commits the longest common prefix of the last two hypotheses (`flush`), drops 1-5 word n-grams that repeat already committed text (`insert`), and trims the audio buffer at a committed segment or sentence after 15 s (`buffer_trimming=("segment", 15)`). `--min-chunk-size 1.0`. Optional VAC (Silero, 500 ms silence ends the utterance at once). Reported 3.3 s latency on long-form speech (IJCNLP 2023 demo paper). The author marks it outdated.
- **SimulStreaming** (ufal): replaces it. **AlignAtt** policy: decode only until the cross-attention reaches `--frame_threshold` frames from the end of audio. A CIF model decides if the last word is complete; without it the last word is always trimmed. About 5x faster than whisper_streaming. Supports `--init_prompt` and static prompts (biasing).
- **WhisperLive** (collabora): faster_whisper, TensorRT and OpenVINO backends. Stabilization in `whisper_live/backend/base.py`: a segment is completed when it is not the last segment and its `no_speech_prob <= 0.45`, or when the same output repeats `same_output_threshold=10` times. Sends the last 10 segments. Trims 30 s of buffer when it passes 45 s. Has a `metrics.py` module.
- **WhisperLiveKit**: packages SimulStreaming and LocalAgreement with diarization. 11k stars; a good reference server.

### sherpa-onnx (k2-fsa)
- Role: on-device and server ONNX runtime for streaming transducer/CTC ASR, VAD, keyword spotting, speaker ID, language ID and TTS. CPU, mobile, WASM.
- **Endpointing rules** (`sherpa-onnx/csrc/endpoint.h`): rule1 = 2.4 s trailing silence even if nothing was decoded; rule2 = 1.2 s trailing silence after something was decoded; rule3 = utterance reaches 20 s. Each rule has `must_contain_nonsilence`, `min_trailing_silence`, `min_utterance_length`. This is a clean, testable endpointing contract.
- **Hotwords** (`sherpa-onnx/csrc/online-recognizer.h`): Aho-Corasick context graph during `modified_beam_search`, `hotwords_score=1.5`, `max_active_paths=4`, plus `blank_penalty` and `rule_fsts` (ITN through FSTs).
- Tamil: no native Tamil streaming model was found in the repo (code search for "tamil" hits only language-ID examples). It can run NeMo CTC/transducer exports, so an IndicConformer ONNX export is a plausible path (OpenVoiceOS publishes hi/te IndicConformer ONNX exports on HF; not verified for ta).

### NVIDIA NeMo (now NVIDIA-NeMo/Speech)
- **Cache-aware streaming FastConformer**: one model trained with several look-aheads. `att_context_size` [70,0] = 0 ms, [70,1] = 80 ms, [70,16] = 480 ms, [70,33] = 1040 ms (worst-case; average about half). English hybrid model WER on LibriSpeech test-other: RNNT 7.0% at 0 ms to 5.4% at 1040 ms (HF `nvidia/stt_en_fastconformer_hybrid_large_streaming_multi`, CC-BY-4.0). Script: `examples/asr/asr_cache_aware_streaming/speech_to_text_cache_aware_streaming_infer.py`.
- Copyable concept: **latency as a runtime knob** on one model, measured as a WER-vs-lookahead curve.
- NVIDIA's own multilingual models (parakeet-tdt-0.6b-v3, canary-1b-v2) cover European languages, **not Tamil**.

### Indic ASR
- **IndicConformer** (AI4Bharat): NeMo hybrid CTC/RNNT, about 120M "large" per language plus a 600M multilingual model. 22 scheduled languages including **Tamil** (`indicconformer_stt_ta_hybrid_ctc_rnnt_large`). Needs AI4Bharat's NeMo fork (`nemo-v2` branch). MIT. The 600M model is **Gated**. The card does not say it is streaming, and these are not the cache-aware variants; treat them as offline per-utterance models. Card reports only Hindi WER 13.2 on Vaani-Benchmark. The card points to the newer Indic-Transcribe.
- **IndicWhisper** (AI4Bharat/vistaar): Whisper fine-tunes for 12 languages. Tamil WER 24.2% on Kathbath and 27.5% on Kathbath-Hard. MIT. Weights are zip files on an object store, not HF.
- **Vistaar benchmark**: 59 benchmarks across Kathbath, FLEURS, CommonVoice, IndicTTS, MUCS, GramVaani in 12 languages, with an eval script. This is the best open evaluation set for Tamil ASR.
- **Indic-Transcribe** (HF `bodhan-ai/indic-transcribe-core` and `-flex`, credited to Bodhan AI / AI4Bharat): built on canary-1b-v2, 1.2B parameters, 25 languages, code-mixed input claimed. Offline only. Tamil OIWER 9.0 on "Voice of India" (vs IndicConformer 16.2). Licence: Indic Open Model License v1.0. Hosting it as an API for others needs written sign-off unless nonprofit, government or academic; large companies need a separate licence. Not a GitHub repo, so no stars.
- **Omnilingual ASR** (Meta): 1600+ languages, CTC and LLM-ASR from 300M to 7B. Offline. Useful as a language-ID or fallback benchmark, not as a live recognizer.
- No Tamil-specific ASR GitHub repo with real stars was found ("tamil asr" search tops out at 9 stars).

## 5. Layer K: speech synthesis

### Indic TTS
- **Indic-TTS** (AI4Bharat): FastPitch + HiFi-GAN per language, 13 languages including **Tamil**. Fast and cheap on CPU or small GPU. Not streaming, but short sentences synthesize quickly. Code MIT; checkpoints on a GitHub release; check the IndicTTS (IIT Madras) data terms. Evaluation: MOS per language (paper).
- **IndicF5** (AI4Bharat): F5-TTS architecture trained on 1417 h (Rasa, IndicTTS, LIMMITS, IndicVoices-R). 11 languages including **Tamil**. Needs a reference clip and its transcript (voice prompting). 24 kHz. HF weights MIT and **Gated**; the GitHub repo has no licence file. Flow matching, GPU, not streaming. Unlike base F5-TTS, the weights are not NC.
- **Indic Parler-TTS** (HF `ai4bharat/indic-parler-tts`, code in huggingface/parler-tts): text-described voice ("a female speaker, clear, slow"), 20+ languages including **Tamil** and English. Apache-2.0, **Gated**. Supports streaming through Parler's streamer, SDPA and torch.compile (`INFERENCE.md`). The parler-tts code repo was last pushed Dec 2024.

### General TTS (no Tamil)
- **Kokoro** (82M, Apache-2.0): very fast, Hindi (`lang_code='h'`) but no Tamil.
- **Chatterbox** (MIT): Multilingual V3 0.5B, 23 languages with Hindi, no Tamil. Turbo 350M and Nano 110M for agents (Nano 3x realtime on 8 CPU cores). Output carries a watermark.
- **Qwen3-TTS** (Apache-2.0): 97 ms first packet claimed, 10 languages, no Tamil.
- **CosyVoice** (Apache-2.0): bidirectional text-in/audio-out streaming. Not an Indic target.
- **F5-TTS**: code MIT, weights **NC** (Emilia data). Triton/TensorRT-LLM path: 253 ms average latency, RTF 0.039 on one L20 (README). Its architecture is the base for IndicF5.
- **coqui-ai/TTS**: unmaintained since Aug 2024 (the idiap fork says so). XTTS-v2 weights are **NC** (CPML). Meta MMS VITS voices it exposes (Tamil exists) are **NC**. Use idiap/coqui-ai-TTS if you need the library.
- **Piper**: rhasspy/piper is archived; the live repo is OHF-Voice/piper1-gpl under **GPL-3.0**.

### Text normalization for TTS (and ITN for ASR)
- **NeMo-text-processing**: WFST grammars (Sparrowhawk-compatible), deterministic. Text normalization languages include `hi` only among Indian languages. Inverse normalization includes `hi`, `hi_en` (code-mixed) and `mr`. **No Tamil.** The `hi_en` grammar is the template for a `ta_en` grammar. Has `normalize_with_audio.py` (pick the normalization that best matches ASR audio) and `run_evaluate.py`.
- AI4Bharat/indic-numtowords (23 stars, MIT): small number-to-words library for Indian languages. Below threshold; check Tamil coverage before use.
- Without TN, Tamil TTS will misread numbers, dates, ward numbers, ticket IDs and English acronyms. This is a hard requirement for any Indic TTS path.

## 6. Speech LLMs and speech-to-speech (role and limits)

- **Moshi** (Kyutai): full-duplex speech-text model, 7B temporal transformer plus Mimi codec (80 ms frames, 1.1 kbps). 160 ms theoretical, about 200 ms practical on an L4 GPU. English only. Weights CC-BY-4.0. Role: proof that listening and speaking at once works. Limit: no tool calls or deterministic control, no Tamil.
- **Kyutai DSM STT/TTS**: delayed-streams modelling. STT 1B en/fr with 0.5 s delay and semantic VAD; 2.6B English with 2.5 s delay. One H100 serves about 400 streams. Unmute wraps these into a cascade. No Tamil.
- **Ultravox** (Fixie): audio encoder projected into an LLM (Llama, Mistral, Gemma). Audio in, streaming text out; still needs TTS. v0.5 language tags include Tamil. MIT, but base LLM licence applies. Limit: no separate transcript to log or confirm unless you also run ASR.
- **Qwen3-Omni, MiniCPM-o**: omni models with streaming speech out and full-duplex claims. Tamil not verified.
- Generic limit for all of these: a civic or transactional agent must confirm entities (names, places, numbers) from a transcript. End-to-end models hide the transcript and make deterministic gates harder. Use them for research or for the "listen" side only, behind the same confirm gates.

## 7. Layer M: latency notes from these sources

| Stage | Number the source gives | Source |
|---|---|---|
| VAD frame | 32 ms (Silero), 10-16 ms (TEN), under 1 ms compute | READMEs |
| VAD end-of-speech hold | 100 ms default, 200-550 ms in frameworks | silero, pipecat, livekit |
| Turn model inference | 10-100 ms CPU (Smart Turn); 1.0 s timeout (LiveKit EOT) | READMEs, `eot/base.py` |
| Endpointing delay | 0.5 s min, 3.0 s max (LiveKit); 1.2 s / 2.4 s rules (sherpa) | `voice/turn.py`, `endpoint.h` |
| Streaming ASR lookahead | 0 / 80 / 480 / 1040 ms (NeMo cache-aware) | HF card |
| Whisper streaming | about 3.3 s (LocalAgreement-2); about 5x faster with AlignAtt | papers/README |
| TTS first audio | 97 ms (Qwen3-TTS), 253 ms avg (F5 TRT-LLM) | READMEs |
| Full duplex | 160-200 ms (Moshi on L4) | README |

Rule of thumb from these numbers: the endpointing delay (500 ms or more) dominates. A turn model that lets you cut it on confident "finished" turns saves more than any ASR or TTS swap.

## 8. Indic readiness

| Need | Best open option today | Tamil | Streaming | Licence risk | Gap |
|---|---|---|---|---|---|
| VAD | Silero | Yes (agnostic) | Yes | None | Tune thresholds on Tamil phone audio |
| Noise / echo | WebRTC APM (LiveKit), RNNoise | n/a | Yes | None | Measure WER with and without NS |
| End of turn | Smart Turn (fine-tune) | **No** | Yes | None (BSD) | No Tamil turn model anywhere; collect data |
| Streaming ASR | none native | **No streaming Tamil model found** | — | — | Biggest gap. Options: chunked IndicConformer with VAD, or LocalAgreement/AlignAtt over IndicWhisper |
| Offline ASR (final pass) | Indic-Transcribe, IndicConformer, IndicWhisper | Yes | No | Indic-Transcribe API-hosting terms; IndicConformer 600M gated | Code-mixed Tanglish WER not published for any |
| ASR benchmark | Vistaar (Kathbath etc.) | Yes | n/a | MIT | No code-mixed or telephone Tamil set |
| Language ID | AI4Bharat IndicLID (40 stars), sherpa-onnx whisper LID | Yes | Partly | check | Per-segment code-switch tags missing |
| TTS | Indic Parler-TTS, IndicF5, Indic-TTS | Yes | Parler only | Gated weights; check data terms | No low-latency streaming Tamil TTS proven |
| Text normalization | NeMo TN (template only) | **No** | n/a | None | Write a `ta` / `ta_en` grammar |
| Inverse normalization | NeMo ITN `hi_en` (template) | **No** | n/a | None | Numbers, ward numbers, dates in Tamil words |
| Speech-to-speech | Ultravox (listen side) | Tagged | Text out | Base LLM licence | Not suitable for confirm-gated flows |

## 9. Concepts our blueprint is missing

These are generic. Each one came from a component above.

1. **Partial stabilization policy.** Mark each partial word as stable or unstable. LocalAgreement-n (commit the common prefix of n hypotheses), AlignAtt (stop decoding near the audio edge), and repeat counters (WhisperLive) are three options. The UI and the LLM should only see stable words, or know which words are unstable.
2. **Last-word trimming.** Drop the last word of a chunk unless an end-of-word detector (CIF) says it is complete.
3. **Rule-based endpointing contract.** Write endpointing as named rules: trailing silence with nothing decoded, trailing silence after speech, maximum utterance length (sherpa-onnx). Test each rule.
4. **Hysteresis in VAD.** Separate start and stop thresholds (`threshold` and `threshold - 0.15`), plus speech padding that never overlaps the previous segment.
5. **Per-language turn thresholds with fallback.** If the turn model has no threshold for a language, say so and fall back to VAD timing (LiveKit `ThresholdOptions`).
6. **Dynamic endpointing delay.** Move the delay between min and max with an EMA of the caller's own pause lengths.
7. **False-interruption recovery.** If an interruption yields no words within a timeout (2 s), resume the agent's speech. Separate this from real barge-in.
8. **Backchannel classification.** Detect "ம்ம் / okay / sari" as backchannels that should not stop TTS or end the turn.
9. **"Wait" turn state.** A third state beside finished and unfinished, for "hold on / ஒரு நிமிஷம்".
10. **Entry-mode conditioning.** Tell the turn model and ASR when the caller is reading digits, an address or a name, so pauses are allowed (Smart Turn roadmap, LiveKit structured-input gains).
11. **Hotword and context biasing.** Contextual graph boosting during beam search (`hotwords_score`), prompt biasing for Whisper (`hotwords`, `init_prompt`). For place names, ward names and department names.
12. **Hallucination guards.** Compression-ratio, log-prob and no-speech thresholds, and a silence-hallucination threshold. Disable `condition_on_previous_text` for short turns.
13. **Confidence calibration.** Map ASR scores and no-speech probability to calibrated confidence per language. Use it to decide when to re-ask or confirm.
14. **Two-pass ASR.** Fast streaming pass for turn-taking and partials, then a stronger offline pass on the final segment for the transcript that drives actions.
15. **Latency as a knob.** One model with selectable lookahead (NeMo `att_context_size`); publish a WER-vs-latency curve per language.
16. **Text normalization and ITN as deterministic grammars.** Separate TN (before TTS) and ITN (after ASR), versioned, with tests. Code-mixed grammars like `hi_en`.
17. **AEC reference stream.** Feed the agent's playback into AEC (`process_reverse_stream`) on server-side legs.
18. **Front-end A/B on WER.** Measure each NS/AGC stage by its effect on downstream WER, not by listening alone.
19. **Open labelled test sets per component.** VAD (TEN `testset/`), turn (Smart Turn test set, TEN finished/unfinished/wait files), ASR (Vistaar). Build the Tamil equivalents.
20. **Licence split check.** Record code licence and weights licence separately, plus gating and "extra conditions" (Agora, LiveKit Model License, Indic Open Model License, CPML, CC-BY-NC).
