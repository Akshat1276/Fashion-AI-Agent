"""
Unit tests for video generation.

All tests mock the Veo API — no real Gemini calls are made.
For a real end-to-end smoke test, set RUN_LIVE_VIDEO_TEST=1.
"""

import importlib
import os
import shutil
import uuid
from pathlib import Path
from unittest import mock

import pytest


# ── Paths ──
OUTPUT_DIR = Path("backend/output/generated")
SAMPLE_VIDEO = Path("backend/tests/sample_videos/sample_reel.mp4")
SAMPLE_IMAGE = Path("backend/tests/sample_images/real_test.jpeg")


@pytest.fixture(autouse=True)
def _clean_generated_videos():
    """Remove any reel_*.mp4 files created during tests."""
    yield
    for f in OUTPUT_DIR.glob("reel_*.mp4"):
        f.unlink(missing_ok=True)


def _load_svc(env_overrides=None):
    """
    Import (or reload) the service module with a mocked genai.Client
    so no real API key is needed.
    """
    env = {"VIDEO_GENERATION_MODE": "mock", "GEMINI_API_KEY": "fake-key-for-tests"}
    if env_overrides:
        env.update(env_overrides)

    with mock.patch.dict(os.environ, env):
        import backend.services.image_and_video_generation_service as svc
        importlib.reload(svc)
        return svc


# ──────────────────────────────────────────────
#  Mock-mode tests (no API calls)
# ──────────────────────────────────────────────

class TestMockMode:
    """Tests that run with VIDEO_GENERATION_MODE=mock."""

    def test_mock_generates_mp4_in_output_dir(self):
        """Mock mode should copy sample video to OUTPUT_DIR with reel_*.mp4 name."""
        svc = _load_svc({"VIDEO_GENERATION_MODE": "mock"})

        result = svc.generate_fashion_reel(
            image_path=SAMPLE_IMAGE,
            prompt="test prompt",
        )

        assert result.exists()
        assert result.suffix == ".mp4"
        assert result.name.startswith("reel_")
        assert result.parent == OUTPUT_DIR

    def test_mock_raises_on_missing_image(self):
        """Should raise FileNotFoundError if reference image doesn't exist."""
        svc = _load_svc({"VIDEO_GENERATION_MODE": "mock"})

        with pytest.raises(FileNotFoundError, match="Image not found"):
            svc.generate_fashion_reel(
                image_path=Path("nonexistent/image.jpg"),
                prompt="test",
            )


# ──────────────────────────────────────────────
#  Real-mode tests (API mocked via unittest.mock)
# ──────────────────────────────────────────────

def _make_mock_operation(success=True):
    """Create a mock operation that simulates Veo completion."""
    mock_video = mock.MagicMock()
    mock_video.video = mock.MagicMock()
    mock_video.video.save = mock.MagicMock(
        side_effect=lambda path: shutil.copy2(str(SAMPLE_VIDEO), path)
    )

    mock_response = mock.MagicMock()
    mock_response.generated_videos = [mock_video]

    op = mock.MagicMock()
    op.done = True
    op.error = None if success else "Generation failed: content policy"
    op.response = mock_response

    return op


class TestRealModeWithMockedAPI:
    """Tests real-mode code paths with the Veo API fully mocked."""

    def test_real_mode_calls_veo_once(self):
        """Real mode should make exactly one generate_videos call."""
        svc = _load_svc({"VIDEO_GENERATION_MODE": "real"})

        mock_op = _make_mock_operation(success=True)

        with mock.patch.object(svc.client.models, "generate_videos", return_value=mock_op) as mock_gen, \
             mock.patch.object(svc.client.files, "download"):

            result = svc.generate_fashion_reel(
                image_path=SAMPLE_IMAGE,
                prompt="test prompt",
            )

            assert mock_gen.call_count == 1
            assert result.suffix == ".mp4"
            assert result.exists()

    def test_real_mode_raises_on_generation_failure(self):
        """Should raise RuntimeError when Veo operation reports failure."""
        svc = _load_svc({"VIDEO_GENERATION_MODE": "real"})

        failed_op = _make_mock_operation(success=False)

        with mock.patch.object(svc.client.models, "generate_videos", return_value=failed_op):
            with pytest.raises(RuntimeError, match="Video generation failed"):
                svc.generate_fashion_reel(
                    image_path=SAMPLE_IMAGE,
                    prompt="test prompt",
                )

    def test_real_mode_timeout(self):
        """Should raise RuntimeError when polling exceeds timeout."""
        svc = _load_svc({"VIDEO_GENERATION_MODE": "real"})

        # Override timeout to be very short for testing
        svc.VIDEO_POLL_TIMEOUT = 0
        svc.VIDEO_POLL_INTERVAL = 0

        never_done_op = mock.MagicMock()
        never_done_op.done = False
        never_done_op.error = None

        with mock.patch.object(svc.client.models, "generate_videos", return_value=never_done_op), \
             mock.patch.object(svc.client.operations, "get", return_value=never_done_op):
            with pytest.raises(RuntimeError, match="timed out"):
                svc.generate_fashion_reel(
                    image_path=SAMPLE_IMAGE,
                    prompt="test prompt",
                )

    def test_veo_config_uses_portrait_aspect_ratio(self):
        """Verify the Veo call uses 9:16 aspect ratio for Instagram Reels."""
        svc = _load_svc({"VIDEO_GENERATION_MODE": "real"})

        mock_op = _make_mock_operation(success=True)

        with mock.patch.object(svc.client.models, "generate_videos", return_value=mock_op) as mock_gen, \
             mock.patch.object(svc.client.files, "download"):

            svc.generate_fashion_reel(
                image_path=SAMPLE_IMAGE,
                prompt="test prompt",
            )

            call_kwargs = mock_gen.call_args_list[0]
            config = call_kwargs.kwargs.get("config") or call_kwargs[1].get("config")
            assert config.aspect_ratio == "9:16"
            assert config.duration_seconds == 8


# ──────────────────────────────────────────────
#  Live end-to-end test (opt-in only)
# ──────────────────────────────────────────────

@pytest.mark.skipif(
    os.getenv("RUN_LIVE_VIDEO_TEST") != "1",
    reason="Live video test skipped — set RUN_LIVE_VIDEO_TEST=1 to enable",
)
class TestLiveVideoGeneration:
    """Real Veo API call — only runs when explicitly opted in."""

    def test_live_generate_reel(self):
        from backend.services.image_and_video_generation_service import (
            generate_fashion_reel,
        )

        prompt = Path(
            "backend/prompts/video/salwar_suit_reel.txt"
        ).read_text(encoding="utf-8")

        result = generate_fashion_reel(
            image_path=SAMPLE_IMAGE,
            prompt=prompt,
        )

        assert result.exists()
        assert result.suffix == ".mp4"
        assert result.stat().st_size > 1000  # should be a real video
