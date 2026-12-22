"""Parse alternating character lines, preserving the original dialogue text."""

import re
from dataclasses import dataclass

LINE = re.compile(r'^\s*(?:\*\*([^:\n]{1,50}):\*\*|([^:\n]{1,50}):)\s*(.*)$')
PAUSE_CUE = re.compile(r'\[(?:pause(?:=([^\]\r\n]*))?|ngừng nhẹ)\]', re.IGNORECASE)


@dataclass(frozen=True)
class Turn:
    speaker: str
    text: str


def parse_dialogue(source: str) -> list[Turn]:
    if not source or not source.strip():
        raise ValueError('Enter a dialogue before generating audio.')

    turns: list[Turn] = []
    for line_number, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        match = LINE.match(line)
        if match:
            speaker = (match.group(1) or match.group(2)).strip()
            spoken = match.group(3).strip()
            if not speaker or not spoken:
                raise ValueError(
                    f'Line {line_number} is missing a speaker name or dialogue.'
                )
            turns.append(Turn(speaker=speaker, text=spoken))
        elif turns:
            prev = turns[-1]
            turns[-1] = Turn(prev.speaker, prev.text + ' ' + line)
        else:
            raise ValueError(f'Use the format “Rosy: Hello…” on line {line_number}.')
    if not turns:
        raise ValueError('No valid dialogue was found.')
    return turns


def validate_speakers(turns: list[Turn], voice_map: dict[str, str]) -> None:
    missing = sorted({t.speaker for t in turns} - set(voice_map))
    if missing:
        raise ValueError(
            'Assign a voice to each of these speakers: ' + ', '.join(missing)
        )


def has_speaker_label(source: str, speaker: str) -> bool:
    """Identify the same labels the parser accepts, including surrounding spaces."""
    for raw in source.splitlines():
        match = LINE.match(raw.strip())
        if match and (match.group(1) or match.group(2)).strip() == speaker:
            return True
    return False


def split_inline_pauses(text: str) -> list[str | float]:
    """Return spoken fragments and durations for explicit inline pauses."""
    parts: list[str | float] = []
    cursor = 0
    for match in PAUSE_CUE.finditer(text):
        spoken = text[cursor : match.start()].strip()
        if spoken:
            parts.append(spoken)
        try:
            duration = 0.25 if match[1] is None else float(match[1])
        except ValueError:
            duration = -1.0
        if not 0 <= duration <= 3:
            raise ValueError('An inline pause must be between 0 and 3 seconds.')
        parts.append(duration)
        cursor = match.end()
    if not parts:
        return [text]
    if spoken := text[cursor:].strip():
        parts.append(spoken)
    if not any(isinstance(part, str) for part in parts):
        raise ValueError('Add spoken text to each line that uses a pause cue.')
    return parts
