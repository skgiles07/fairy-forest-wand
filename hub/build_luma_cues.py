"""Derive reproducible mouth-open cues from the existing local story MP3 bank.

    python3 hub/build_luma_cues.py
    python3 hub/build_luma_cues.py --check
    python3 hub/build_luma_cues.py --self-test

No speech API, transcription request, or audio changes. FFmpeg decodes each
unique manifest file to mono PCM. The resulting RMS envelope approximates
mouth opening; it is not a phoneme/viseme alignment or dialogue rewrite.
"""
from __future__ import annotations

import argparse
from array import array
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
STATIC = HERE / 'static'
DEFAULT_MANIFEST = STATIC / 'audio' / 'manifest.json'
DEFAULT_OUTPUT = STATIC / 'audio' / 'openai' / 'luma-cues.json'
SAMPLE_RATE = 16000
HOP_SECONDS = 0.04


def percentile(values, fraction):
    ordered = sorted(values)
    if not ordered:
        return 0.0
    position = fraction * (len(ordered) - 1)
    low = int(position)
    high = min(low + 1, len(ordered) - 1)
    return ordered[low] + (ordered[high] - ordered[low]) * (position - low)


def envelope(samples, sample_rate=SAMPLE_RATE):
    """40 ms RMS, adaptive silence gate, fast attack, gentle release.

    Time stamps use each analysis window's center. First/last closed cues
    bound interpolation. Sustained silence is exactly zero, not a noise-driven
    mouth tremor. The source audio timeline is never trimmed or stretched.
    """
    if not samples:
        return {'duration': 0.0, 'cues': [[0.0, 0.0]]}
    hop = max(1, round(sample_rate * HOP_SECONDS))
    duration = len(samples) / sample_rate
    raw_rms = []
    centers = []
    for start in range(0, len(samples), hop):
        block = samples[start:start + hop]
        rms = math.sqrt(sum((sample / 32768.0) ** 2 for sample in block) / len(block))
        raw_rms.append(rms)
        centers.append((start + len(block) / 2) / sample_rate)
    reference = percentile(raw_rms, 0.95)
    gate = max(0.003, reference * 0.055)
    span = max(reference - gate, 0.0001)
    targets = [0.0 if rms <= gate else min(1.0, ((rms - gate) / span) ** 0.65) for rms in raw_rms]
    cues = [[0.0, 0.0]]
    previous = 0.0
    silent_frames = 0
    for time, target in zip(centers, targets):
        silent_frames = silent_frames + 1 if target == 0 else 0
        tau = 0.018 if target > previous else 0.045
        blend = 1 - math.exp(-HOP_SECONDS / tau)
        value = previous + blend * (target - previous)
        # Close fully after 80 ms of analysis silence. Leading silence stays closed.
        if silent_frames >= 2 or value < 0.012:
            value = 0.0
        value = min(1.0, max(0.0, value))
        cues.append([round(time, 6), round(value, 3)])
        previous = value
    cues.append([round(duration, 6), 0.0])
    return {'duration': round(duration, 6), 'cues': cues}


def decode(path, ffmpeg):
    result = subprocess.run(
        [ffmpeg, '-hide_banner', '-loglevel', 'error', '-i', str(path),
         '-vn', '-ac', '1', '-ar', str(SAMPLE_RATE), '-f', 's16le', '-acodec', 'pcm_s16le', 'pipe:1'],
        check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    samples = array('h')
    samples.frombytes(result.stdout)
    if sys.byteorder != 'little':
        samples.byteswap()
    if not samples:
        raise ValueError(f'No decoded samples: {path}')
    return samples


def manifest_sources(path):
    manifest = json.loads(Path(path).read_text())
    unique = sorted({entry['file'] for entry in manifest['entries'].values()})
    if not unique:
        raise ValueError('The narration manifest has no audio entries')
    sources = []
    for name in unique:
        source = (STATIC / name).resolve()
        if not source.is_relative_to(STATIC.resolve()) or source.suffix.lower() != '.mp3':
            raise ValueError(f'Expected a local MP3 under hub/static: {name}')
        if not source.is_file():
            raise ValueError(f'Manifest audio is missing: {name}')
        sources.append((name, source))
    return sources


def validate(entry):
    duration = entry['duration']
    cues = entry['cues']
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError('Cue duration must be positive')
    if len(cues) < 3 or cues[0] != [0.0, 0.0] or cues[-1] != [duration, 0.0]:
        raise ValueError('Cue endpoints must close the mouth at zero and decoded duration')
    if not all(0 <= value <= 1 and math.isfinite(value) for _, value in cues):
        raise ValueError('Cue amplitudes must be finite values in [0,1]')
    if not all(a[0] < b[0] for a, b in zip(cues, cues[1:])):
        raise ValueError('Cue times must increase strictly')
    if any(time < 0 or time > duration for time, _ in cues):
        raise ValueError('Cue time outside decoded audio duration')
    if any(b[0] - a[0] > HOP_SECONDS + 0.00001 for a, b in zip(cues, cues[1:])):
        raise ValueError('Cue interval exceeds the analysis hop')


def build(manifest, ffmpeg, jobs):
    sources = manifest_sources(manifest)

    def one(source):
        name, path = source
        entry = envelope(decode(path, ffmpeg))
        validate(entry)
        return name, entry

    with ThreadPoolExecutor(max_workers=jobs) as pool:
        entries = dict(pool.map(one, sources))
    # Sorted sources and no wall-clock metadata make output byte-for-byte stable.
    return {'version': 1, 'method': 'audio-envelope', 'sample_rate': SAMPLE_RATE,
            'hop_seconds': HOP_SECONDS, 'entries': entries}


def self_test():
    silence = array('h', [0]) * (SAMPLE_RATE * 2)
    quiet = envelope(silence)
    validate(quiet)
    assert quiet['duration'] == 2.0
    assert all(value == 0 for _, value in quiet['cues'])
    noise = array('h', [40, -40]) * SAMPLE_RATE
    assert all(value == 0 for _, value in envelope(noise)['cues']), 'Quiet noise must stay gated'
    # A known tone in the middle of silence checks timeline alignment, range,
    # smoothing, onset, and clean closure without relying on an audio API.
    tone = array('h', [int(math.sin(i * 2 * math.pi * 220 / SAMPLE_RATE) * 9000) for i in range(SAMPLE_RATE)])
    signal = array('h', [0]) * (SAMPLE_RATE // 2) + tone + array('h', [0]) * (SAMPLE_RATE // 2)
    first = envelope(signal)
    validate(first)
    assert first == envelope(signal), 'Identical PCM must produce identical cues'
    assert all(value == 0 for time, value in first['cues'] if time <= 0.46 or time >= 1.58)
    assert max(value for _, value in first['cues']) > 0.95
    assert any(0.1 < value < 0.95 for _, value in first['cues']), 'Attack/release must be smoothed'
    active = [(time, value) for time, value in first['cues'] if value > 0]
    assert 0.48 <= active[0][0] <= 0.54
    assert 1.48 <= active[-1][0] <= 1.58
    # Non-hop-aligned source lengths still end at the exact PCM duration.
    short = envelope(signal[:SAMPLE_RATE + 173])
    validate(short)
    assert short['duration'] == round((SAMPLE_RATE + 173) / SAMPLE_RATE, 6)
    print('self-test ok: silence, noise gate, duration, timing, range, smoothing, deterministic PCM, partial final window')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument('--ffmpeg', default=shutil.which('ffmpeg'))
    parser.add_argument('--jobs', type=int, default=4)
    parser.add_argument('--check', action='store_true', help='Regenerate in memory and compare; do not write')
    parser.add_argument('--self-test', action='store_true', help='Run deterministic synthetic-signal tests only')
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.ffmpeg:
        parser.error('FFmpeg is required for local MP3 decoding')
    if args.jobs < 1 or args.jobs > 16:
        parser.error('--jobs must be between 1 and 16')
    payload = build(args.manifest, args.ffmpeg, args.jobs)
    text = json.dumps(payload, separators=(',', ':'), ensure_ascii=False) + '\n'
    if args.check:
        if not args.output.is_file() or args.output.read_text() != text:
            raise SystemExit('cue check failed: output differs from current local audio; run builder')
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        temporary = args.output.with_suffix('.json.tmp')
        temporary.write_text(text)
        temporary.replace(args.output)
    entries = payload['entries']
    print(json.dumps({'status': 'check ok' if args.check else 'built', 'clips': len(entries),
                      'seconds': round(sum(e['duration'] for e in entries.values()), 2),
                      'cues': sum(len(e['cues']) for e in entries.values()),
                      'bytes': len(text.encode()), 'sha256': hashlib.sha256(text.encode()).hexdigest(),
                      'output': str(args.output)}))


if __name__ == '__main__':
    main()
