# Voice coordinator import boundary — 3 December 2026

**Pinned upstream:** `siddsachar/row-bot@29f38e47f76e41ba86e866b5d91454f4fd4899c1`  
**Status:** source inspection complete; direct-file runtime probe pending.

## Observed Windows probe

The normal package import:

```powershell
py -3.13 -S -c "from row_bot.voice.coordinator import VoiceSessionCoordinator; print('VOICE_COORDINATOR_IMPORT_OK')"
```

failed before reaching `coordinator.py`:

```
row_bot/voice/__init__.py
  import numpy as np
ModuleNotFoundError: No module named 'numpy'
```

This is a package-initialization failure, not evidence that the coordinator module itself requires NumPy.

## Source boundary

At the pinned commit, `voice/coordinator.py` imports only Python standard-library modules:

- `collections.deque`
- `dataclasses`
- `threading`
- `time`
- `typing.Literal`

It does not import `row_bot.voice`, NumPy, Whisper, SenseVoice, ONNX Runtime, or a model runtime. The module defines session state, callback identity, event tracking, realtime latency bookkeeping, transcript de-duplication and output-echo tracking.

The package initializer is substantially heavier: it imports NumPy and `row_bot.data_paths`, and defines the speech-to-text service. That service lazily loads faster-whisper and SenseVoice integrations, but NumPy is an eager package-level dependency. Importing `row_bot.voice.coordinator` normally therefore triggers an unnecessary dependency for the coordinator.

## Safe next probe

Verify the coordinator source file directly, without importing the `row_bot.voice` package initializer:

```powershell
py -3.13 -S -c "import importlib.util,sys; p=r'upstream\\row-bot\\src\\row_bot\\voice\\coordinator.py'; s=importlib.util.spec_from_file_location('hlna_probe_voice_coordinator',p); m=importlib.util.module_from_spec(s); sys.modules[s.name]=m; s.loader.exec_module(m); c=m.VoiceSessionCoordinator(); print('VOICE_COORDINATOR_DIRECT_IMPORT_OK'); print(type(c).__name__)"
```

This is a disposable import/instantiation check only. It does not load a microphone, audio device, model, or network service.

## Reuse decision

Do not install NumPy or the Row-Bot voice extras to obtain the coordinator. If the direct-file probe passes, treat the coordinator as a small source-adaptation candidate, not a package dependency. Before any code reuse, review the module's behavioral contract, Apache-2.0 attribution/NOTICE requirements, and whether HLNA needs its full realtime-specific state model. Prefer adapting only the minimal session lifecycle and callback-generation safeguards that fit HLNA's own voice architecture.

Voice remains optional and outside the default runtime profile. No upstream voice source has been copied into `src/hlna`, and no audio runtime has been installed or tested.
