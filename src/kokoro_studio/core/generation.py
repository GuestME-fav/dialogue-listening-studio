"""UI-independent generation service."""

import math
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .audio import SAMPLE_RATE, export_turns
from .dialogue import Turn, has_speaker_label, parse_dialogue, validate_speakers
from .pitch import shift_pitch
from .voices import VOICES


@dataclass(frozen=True)
class GeneratedAudio:
    wav_path: str
    duration: float
    turn_count: int
    speaker_count: int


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
) -> GeneratedAudio:
    """Generate turns using speaker-specific pitch with a shared fallback."""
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

    def synthesize_turns() -> Iterable[np.ndarray]:
        for index, turn in enumerate(turns):
            if progress is not None:
                progress(index, len(turns))
            clip = np.asarray(
                engine(turn.text, voices[turn.speaker], speed), dtype=np.float32
            )
            if clip.ndim != 1 or not clip.size or not np.isfinite(clip).all():
                raise RuntimeError(f'Turn {index + 1} produced invalid audio.')
            yield shift_pitch(clip, pitches[turn.speaker])

    path, frames = export_turns(synthesize_turns(), pause, Path(output_dir))
    return GeneratedAudio(
        wav_path=path,
        duration=frames / SAMPLE_RATE,
        turn_count=len(turns),
        speaker_count=len({turn.speaker for turn in turns}),
    )
