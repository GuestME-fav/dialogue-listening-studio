"""UI-independent generation service."""

import math
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .audio import SAMPLE_RATE, export_turns
from .cancellation import GenerationControl
from .dialogue import (
    Turn,
    has_speaker_label,
    parse_dialogue,
    split_inline_pauses,
    validate_speakers,
)
from .direction import Direction, direct_fragments
from .pitch import shift_pitch
from .voices import VOICES


@dataclass(frozen=True)
class GeneratedAudio:
    wav_path: str
    duration: float
    turn_count: int
    speaker_count: int


def _balance_turn(
    clip: np.ndarray, speaker: str, gains: dict[str, float]
) -> np.ndarray:
    magnitude = np.abs(clip)
    peak = float(magnitude.max())
    active = magnitude[magnitude >= max(0.001, peak * 0.08)]
    if not active.size:
        return clip
    # Reuse the first audible turn's gain so later emphasis and quieter lines survive.
    if speaker not in gains:
        rms = peak * float(np.sqrt(np.mean((active / peak) ** 2, dtype=np.float64)))
        gains[speaker] = max(0.5, min(2.0, 0.12 / rms))
    return clip * min(gains[speaker], 0.89 / peak)


def generate_audio(
    text: str,
    assignments: Iterable[tuple[str, str]],
    speed: float,
    pause: float,
    output_dir: str | Path,
    *,
    engine: Callable[[str, str, float], np.ndarray],
    progress: Callable[[int, int], None] | None = None,
    allow_unlabeled: bool = True,
    pitch: int = 0,
    speaker_pitches: Mapping[str, int] | None = None,
    balance_speakers: bool = False,
    directions: Mapping[str, Direction] | None = None,
    directed_engine: Callable[[str, Direction], np.ndarray] | None = None,
    control: GenerationControl | None = None,
) -> GeneratedAudio:
    """Generate turns with speaker pitch, inline pauses, and optional level balancing."""
    if control is not None:
        control.check()
    if not math.isfinite(speed) or not 0.7 <= speed <= 1.2:
        raise ValueError('Invalid speech speed.')
    if not math.isfinite(pause) or not 0 <= pause <= 3:
        raise ValueError('Invalid pause duration.')
    pairs = [(n.strip(), v) for n, v in assignments if n.strip()]
    if not 1 <= len(pairs) <= 4 or len(dict(pairs)) != len(pairs):
        raise ValueError('Enter one to four distinct speaker names.')
    if any(voice not in VOICES for _, voice in pairs):
        raise ValueError('An unsupported voice was selected.')
    voices = {name: VOICES[voice] for name, voice in pairs}
    overrides = {} if speaker_pitches is None else speaker_pitches
    pitches = {name: overrides.get(name, pitch) for name in voices}
    if any(
        type(value) is not int or not -6 <= value <= 6 for value in pitches.values()
    ):
        raise ValueError('Pitch must be between -6 and 6 semitones.')
    if not text.strip():
        raise ValueError('Enter some text.')
    if allow_unlabeled and len(pairs) == 1 and not has_speaker_label(text, pairs[0][0]):
        turns = [Turn(pairs[0][0], text.strip())]
    else:
        turns = parse_dialogue(text)
    validate_speakers(turns, voices)
    fragments = [split_inline_pauses(turn.text) for turn in turns]
    if (directions is None) != (directed_engine is None):
        raise ValueError(
            'Expressive speech requires character directions and a local engine.'
        )
    directed = None
    if directions is not None:
        if set(voices) - set(directions):
            raise ValueError('Set a direction for each speaker.')
        for name in voices:
            directions[name].instructions()
        directed = [
            direct_fragments(parts, directions[turn.speaker])
            for turn, parts in zip(turns, fragments, strict=True)
        ]
    gains: dict[str, float] = {}

    def synthesize_turns() -> Iterable[np.ndarray]:
        for index, (turn, parts) in enumerate(zip(turns, fragments, strict=True)):
            if control is not None:
                control.check()
            if progress is not None:
                progress(index, len(turns))
            clips = []
            for fragment in parts if directed is None else directed[index]:
                if isinstance(fragment, float):
                    clips.append(np.zeros(round(fragment * SAMPLE_RATE), np.float32))
                    continue
                if isinstance(fragment, tuple) and directed_engine is not None:
                    samples = directed_engine(*fragment)
                else:
                    samples = engine(fragment, voices[turn.speaker], speed)
                if control is not None:
                    control.check()
                clip = np.asarray(samples, dtype=np.float32)
                if clip.ndim != 1 or not clip.size or not np.isfinite(clip).all():
                    raise RuntimeError(f'Turn {index + 1} produced invalid audio.')
                clips.append(shift_pitch(clip, pitches[turn.speaker]))
            joined = clips[0] if len(clips) == 1 else np.concatenate(clips)
            yield (
                _balance_turn(joined, turn.speaker, gains)
                if balance_speakers
                else joined
            )
        if control is not None:
            control.check()

    path, frames = export_turns(synthesize_turns(), pause, Path(output_dir))
    return GeneratedAudio(
        wav_path=path,
        duration=frames / SAMPLE_RATE,
        turn_count=len(turns),
        speaker_count=len({turn.speaker for turn in turns}),
    )
