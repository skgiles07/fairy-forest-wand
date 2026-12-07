# Local mouth-opening cues

`hub/build_luma_cues.py` derives mouth-opening values from the existing local MP3 bank. It does not call a speech API, rewrite dialogue, trim silence, or change playback speed.

The current `hub/static/audio/openai/luma-cues.json` covers all 71 unique files referenced by `audio/manifest.json`, including every Luma passage and the tutorial ending. There are 18,926 cues across 750.2 seconds of decoded audio; the compact JSON is approximately 239 KB.

```json
{
  "version": 1,
  "method": "audio-envelope",
  "sample_rate": 16000,
  "hop_seconds": 0.04,
  "entries": {
    "audio/openai/hash.mp3": {
      "duration": 12.7,
      "cues": [[0, 0], [0.02, 0], [0.06, 0.137], [12.7, 0]]
    }
  }
}
```

The sample above illustrates the format, not a real clip’s full data. Keys match the narration manifest’s relative `file` path. Linear interpolation between neighboring cue timestamps gives a mouth-opening value from zero to one at the audio element’s current time. The first and last values close the mouth. Pausing, muting, ending, or switching away from narration should close the visible mouth independently of stored cues.

FFmpeg decodes mono PCM at 16 kHz. Forty-millisecond RMS windows drive an adaptive silence gate, percentile normalization, a fast attack, and a short release. Sustained silence closes fully instead of producing tiny noise-driven movements. The source timeline stays unchanged, so browser `currentTime` can seek or replay without restarting a separate animation clock.

These are audio-envelope cues: they align opening/closing with the actual recorded voice’s energy. They do **not** identify phonemes or prescribe precise lip shapes for individual words. A mouth-open morph can use them directly; richer phonetic visemes would require another alignment method.

## Rebuild and verify

```sh
python3 hub/build_luma_cues.py --self-test
python3 hub/build_luma_cues.py
python3 hub/build_luma_cues.py --check
```

The self-test covers silence, a low-noise gate, known signal onset/offset, amplitude range, smoothing, non-aligned final windows, and deterministic PCM processing. `--check` decodes the current manifest again and requires byte-identical JSON without modifying output. Every generated entry is checked for strictly increasing timestamps, bounded amplitudes, closed endpoints, valid duration, and at most 40 ms between cue samples.

Delivery checks confirmed complete coverage of the current 71-file manifest, varied speech values and exact silence in every clip, and agreement between decoded cue durations and MP3 container durations for the tutorial’s first passage and ending. Live avatar interpolation and pause/replay behavior are verified separately by frontend integration.
