"""Character identity, delivery presets, and scoped inline cues."""

import re
from dataclasses import dataclass, replace

PERSONALITIES = {
    'Natural': 'Use relaxed, everyday phrasing.',
    'Warm': 'Make the phrasing friendly and attentive.',
    'Measured': 'Place emphasis thoughtfully, with clear phrasing.',
    'Lively': 'Use responsive phrasing with naturally varied emphasis.',
    'Reserved': 'Keep the phrasing simple and understated.',
}
EMOTIONS = {
    'neutral': 'Speak in a neutral, conversational voice.',
    'happy': 'Speak in a cheerful, smiling voice with a bright lift on key words.',
    'calm': 'Speak in a calm, reassuring voice with even phrasing.',
    'angry': 'Let irritation show through firm stress on key words.',
    'sad': 'Speak with quiet sadness and gentle emphasis.',
    'laugh': 'Sound amused, with a smile in the voice and clear words.',
    'sob': 'Let a slight catch in the voice suggest that the speaker is tearful.',
}
INTENSITIES = {
    'Subtle': 'Keep the expression light and the words clear.',
    'Moderate': 'Use the pace and volume of an everyday conversation.',
    'Strong': 'Give key words more emphasis at conversational volume.',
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
        # Give emotion priority. Personality describes phrasing, while intensity
        # changes emphasis so a gentle read can still sound bright.
        style = EMOTIONS[self.emotion] + ' ' + PERSONALITIES[self.personality]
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
