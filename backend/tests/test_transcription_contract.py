import io
import asyncio
from types import SimpleNamespace

import pytest
from fastapi import HTTPException
from starlette.datastructures import UploadFile

from app.routers.police import router, transcribe_statement


def test_audio_upload_returns_explicit_501_without_transcriber():
    audio = UploadFile(filename="statement.wav", file=io.BytesIO(b"audio"))
    with pytest.raises(HTTPException) as error:
        asyncio.run(transcribe_statement(file=audio, current_user=SimpleNamespace(id=1, role="police")))
    assert error.value.status_code == 501
    assert "transcription is not yet implemented" in error.value.detail
    route = next(item for item in router.routes if item.path.endswith("/transcribe"))
    assert 501 in route.responses
