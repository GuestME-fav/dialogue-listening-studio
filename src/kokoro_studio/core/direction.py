"""Character identity, delivery presets, and scoped inline cues."""

import re
from dataclasses import dataclass, replace

PERSONALITIES = {
    'Natural': 'Speak conversationally with clear phrasing and natural cadence.',
    'Warm': 'Sound warm, approachable, and attentive.',
    'Measured': 'Speak thoughtfully, with precise and unhurried phrasing.',
    'Lively': 'Sound animated and spontaneous, with varied emphasis.',
    'Reserved': 'Sound restrained and reflective, with understated emphasis.',
}
EMOTIONS = {
    'neutral': 'Keep the delivery emotionally neutral.',
    'happy': 'Sound genuinely happy.',
    'calm': 'Sound calm and reassuring.',
    'angry': 'Sound angry, with firm emphasis and clear diction.',
    'sad': 'Sound sad, with a soft, vulnerable delivery.',
    'laugh': 'Speak with an amused, lightly laughing delivery.',
    'sob': 'Speak tearfully, as if holding back quiet sobs.',
}
INTENSITIES = {
    'Subtle': 'Keep the emotion subtle and easy to understand.',
    'Moderate': 'Make the emotion clear and conversational.',
    'Strong': 'Make the emotion pronounced while keeping the words intelligible.',
}
EXPRESSIVE_VOICES = {
    'aiden': 'Aiden',
    'ryan': 'Ryan',
    'vivian': 'Vivian',
    'serena': 'Serena',
}
_CUE = re.compile(r'\[(' + '|'.join(EMOTIONS) + r')(?:=([^\]\r\n]*))?\]', re.IGNORECASE)


@dataclass(frozen=True)
class Direction:
    voice: str = 'aiden'
    personality: str = 'Natural'
    emotion: str = 'neutral'
    intensity: str = 'Moderate'

    def instructions(self) -> str:
        if (
            self.voice not in EXPRESSIVE_VOICES
            or self.personality not in PERSONALITIES
            or self.emotion not in EMOTIONS
            or self.intensity not in INTENSITIES
        ):
            raise ValueError('Select a supported character direction.')
        style = PERSONALITIES[self.personality] + ' ' + EMOTIONS[self.emotion]
        return (
            style
            if self.emotion == 'neutral'
            else style + ' ' + INTENSITIES[self.intensity]
        )


def direct_fragments(
    parts: list[str | float], default: Direction
) -> list[tuple[str, Direction] | float]:
    """Apply each cue to the following words in this turn, across pauses."""
    current = default
    pending = False
    segments = []
    for part in parts:
        if isinstance(part, float):
            segments.append(part)
            continue
        cursor = 0
        for match in _CUE.finditer(part):
            if spoken := part[cursor : match.start()].strip():
                segments.append((spoken, current))
            elif pending:
                raise ValueError('Add spoken text after each emotion cue.')
            intensity = (
                default.intensity if match[2] is None else match[2].strip().title()
            )
            if intensity not in INTENSITIES:
                raise ValueError('Use subtle, moderate or strong after an emotion cue.')
            current = replace(default, emotion=match[1].lower(), intensity=intensity)
            pending = True
            cursor = match.end()
        if spoken := part[cursor:].strip():
            segments.append((spoken, current))
            pending = False
    if pending:
        raise ValueError('Add spoken text after each emotion cue.')
    return segments
