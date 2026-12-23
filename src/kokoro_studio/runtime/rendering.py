"""Render a desktop draft using its selected local speech engine."""

from collections.abc import Callable
from contextlib import nullcontext
from functools import partial
from pathlib import Path

from kokoro_studio.core.cancellation import GenerationControl
from kokoro_studio.core.generation import GeneratedAudio, generate_audio
from kokoro_studio.runtime.expressive import expressive_engine
from kokoro_studio.runtime.kokoro import synthesize
from kokoro_studio.runtime.projects import Draft


def render_draft(
    draft: Draft,
    output_dir: Path,
    *,
    control: GenerationControl,
    progress: Callable[[int, int], None],
    cache_only: bool,
    on_asset_transfer: Callable[[str, bool], None],
    runtime_archive: str,
    expressive_model: str,
) -> GeneratedAudio:
    """Validate and render a draft, keeping optional model setup out of the UI."""
    control.check()
    if not draft.title:
        raise ValueError('Enter a project name.')
    engine = partial(
        synthesize,
        cache_only=cache_only,
        on_asset_transfer=on_asset_transfer,
        control=control,
    )
    directions = None
    runtime = nullcontext()
    if draft.expressive:
        directions = {
            name.strip(): profile
            for (name, _), profile in zip(draft.speakers, draft.directions, strict=True)
            if name.strip()
        }
        runtime = expressive_engine(runtime_archive, expressive_model, control=control)

    with runtime as director:
        return generate_audio(
            draft.text,
            draft.speakers,
            draft.speed,
            draft.pause,
            output_dir,
            engine=engine,
            progress=progress,
            balance_speakers=draft.balance_speakers,
            speaker_pitches={
                name.strip(): pitch
                for (name, _), pitch in zip(
                    draft.speakers, draft.speaker_pitches, strict=True
                )
            },
            directions=directions,
            directed_engine=director,
            control=control,
        )
