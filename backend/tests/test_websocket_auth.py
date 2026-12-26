"""WebSocket authentication requires a text frame before any chat traffic."""

from unittest.mock import AsyncMock

import pytest
from fastapi import WebSocket

from app.api.ws import websocket_chat


@pytest.mark.parametrize(
    "frame", [{"bytes": b"binary"}, {"bytes": b"binary", "text": None}]
)
async def test_binary_auth_frame_closes_with_4001(frame):
    receive = AsyncMock(
        side_effect=[
            {"type": "websocket.connect"},
            {"type": "websocket.receive", **frame},
        ]
    )
    send = AsyncMock()
    socket = WebSocket({"type": "websocket", "headers": []}, receive, send)

    await websocket_chat(socket, "test-match")

    send.assert_awaited_with(
        {"type": "websocket.close", "code": 4001, "reason": "Invalid auth message"}
    )
