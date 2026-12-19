"""Parse alternating character lines, preserving the original dialogue text."""

import re
from dataclasses import dataclass

LINE = re.compile(r'^\s*(?:\*\*([^:\n]{1,50}):\*\*|([^:\n]{1,50}):)\s*(.*)$')


@dataclass(frozen=True)
class Turn:
    speaker: str
    text: str


def parse_dialogue(source: str) -> list[Turn]:
    if not source or not source.strip():
        raise ValueError('Hãy nhập nội dung hội thoại trước khi tạo âm thanh.')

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
                    f'Dòng {line_number}: Thiếu tên nhân vật hoặc lời thoại.'
                )
            turns.append(Turn(speaker=speaker, text=spoken))
        elif turns:
            prev = turns[-1]
            turns[-1] = Turn(prev.speaker, prev.text + ' ' + line)
        else:
            raise ValueError(
                f'Dòng {line_number}: Hãy dùng định dạng Rosy: Xin chào...'
            )
    if not turns:
        raise ValueError('Không tìm thấy lời thoại hợp lệ.')
    return turns


def validate_speakers(turns: list[Turn], voice_map: dict[str, str]) -> None:
    missing = sorted({t.speaker for t in turns} - set(voice_map))
    if missing:
        raise ValueError('Chưa gán giọng cho nhân vật: ' + ', '.join(missing))


def has_speaker_label(source: str, speaker: str) -> bool:
    """Identify the same labels the parser accepts, including surrounding spaces."""
    for raw in source.splitlines():
        match = LINE.match(raw.strip())
        if match and (match.group(1) or match.group(2)).strip() == speaker:
            return True
    return False
