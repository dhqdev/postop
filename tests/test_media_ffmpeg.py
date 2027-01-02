"""Testes de integração com ffmpeg real (rápidos, vídeos sintéticos)."""

import shutil
from pathlib import Path

import pytest

from app import media

pytestmark = pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="ffmpeg ausente")


def _source_video(path: Path, seconds: int = 4) -> Path:
    media.ffmpeg(
        "-f",
        "lavfi",
        "-i",
        f"testsrc=size=1280x720:rate=30:duration={seconds}",
        "-f",
        "lavfi",
        "-i",
        f"sine=frequency=440:duration={seconds}",
        "-c:v",
        "libx264",
        "-preset",
        "ultrafast",
        "-c:a",
        "aac",
        "-shortest",
        str(path),
    )
    return path


def test_render_clip_vertical_with_subtitles(tmp_path):
    src = _source_video(tmp_path / "src.mp4")
    ass = tmp_path / "s.ass"
    ass.write_text(
        media.build_ass([media.Word(0.1, 0.6, "Olá"), media.Word(0.6, 1.2, "TikTok")]), encoding="utf-8"
    )
    out = tmp_path / "out.mp4"
    media.render_clip(src, out, 0.5, 2.5, ass, mode="blur", center_x=None)
    assert media.video_size(out) == (1080, 1920)
    assert 1.8 <= media.duration_of(out) <= 2.3
    assert media.has_audio(out)
    thumb = media.thumbnail(out, tmp_path / "t.jpg")
    assert thumb.exists()


def test_transcribe_passes_decoded_audio_to_whisper(tmp_path, monkeypatch):
    """O Whisper recebe o áudio já decodificado (16 kHz mono), sem depender do PyAV."""
    import sys
    import types

    import numpy as np

    src = _source_video(tmp_path / "src.mp4", seconds=2)
    got = {}

    class FakeWhisper:
        def __init__(self, size, **kw):
            got["size"] = size

        def transcribe(self, audio, **kw):
            got["audio"], got["kw"] = audio, kw
            w = types.SimpleNamespace(start=0.1, end=0.5, word=" Olá")
            return iter([types.SimpleNamespace(words=[w])]), None

    monkeypatch.setitem(sys.modules, "faster_whisper", types.SimpleNamespace(WhisperModel=FakeWhisper))
    monkeypatch.setattr(media, "_whisper_cache", {})
    words = media.transcribe(src, "tiny", "pt", tmp_path / "models")
    assert [w.text for w in words] == [" Olá"]
    audio = got["audio"]
    assert isinstance(audio, np.ndarray) and audio.dtype == np.float32
    assert abs(len(audio) / 16000 - 2.0) < 0.1
    assert 0.1 < float(np.abs(audio).max()) <= 1.0
    assert got["kw"]["language"] == "pt" and got["kw"]["word_timestamps"] is True
    assert not list(tmp_path.glob("*.f32"))
