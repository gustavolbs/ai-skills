# transcricao

Hears audio and aligns it with the script. Shared by `low-poly` and `voz`.

- `ouve(a, sr)` returns `(text, [(word, start_s), ...])`. Uses faster-whisper `large-v3-turbo` on CPU (int8). The model loads once per process.
- `alinha(alvo, ouvidas, fim)` returns the start time of each script word.
- `confere(alvo, ouvidas, pronuncia)` lists script words (3+ letters) that were not heard.
- `normaliza(s)` lowercases and strips accents and symbols.

Run tests (serial) with the venv:

    ~/WORK/_ferramentas/voz-venv/bin/python -m pytest video/transcricao -q

Timing: Whisper word starts run about 0.1 to 0.4 s early (most after a pause). Timings for the factory come from ElevenLabs alignment, not from here.
