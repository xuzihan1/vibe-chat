from fastapi.testclient import TestClient


ORIGIN = {"origin": "http://localhost:3000"}


def test_two_clients_receive_ordered_messages_and_cleanup(client: TestClient):
    with client.websocket_connect("/ws/probe?connection_id=one", headers=ORIGIN) as one:
        assert one.receive_json()["type"] == "connected"
        with client.websocket_connect("/ws/probe?connection_id=two", headers=ORIGIN) as two:
            assert two.receive_json()["type"] == "connected"
            one.send_json(
                {"type": "probe_message", "command_id": "a", "payload": {"text": "first"}}
            )
            assert one.receive_json()["sequence"] == 1
            assert two.receive_json()["sequence"] == 1
            two.send_json(
                {"type": "probe_message", "command_id": "b", "payload": {"text": "second"}}
            )
            assert one.receive_json()["sequence"] == 2
            assert two.receive_json()["sequence"] == 2
            assert client.app.state.store.counts() == (2, 2)
        assert client.app.state.store.counts() == (1, 2)
    assert client.app.state.store.counts() == (0, 0)


def test_duplicate_command_is_rejected(client: TestClient):
    with client.websocket_connect("/ws/probe?connection_id=one", headers=ORIGIN) as socket:
        socket.receive_json()
        payload = {
            "type": "probe_message",
            "command_id": "same",
            "payload": {"text": "hello"},
        }
        socket.send_json(payload)
        assert socket.receive_json()["sequence"] == 1
        socket.send_json(payload)
        assert socket.receive_json()["code"] == "DUPLICATE_COMMAND"


def test_startup_clears_stale_runtime(settings, transport):
    from app.main import create_app

    first = create_app(settings, provider_transport=transport)
    with TestClient(first) as client:
        with client.websocket_connect("/ws/probe?connection_id=old", headers=ORIGIN) as socket:
            socket.receive_json()
            socket.send_json(
                {"type": "probe_message", "command_id": "old", "payload": {"text": "stale"}}
            )
            socket.receive_json()
            assert client.app.state.store.counts() == (1, 1)

    second = create_app(settings, provider_transport=transport)
    with TestClient(second) as client:
        assert client.app.state.store.counts() == (0, 0)


def test_disallowed_origin_is_closed(client: TestClient):
    from starlette.websockets import WebSocketDisconnect

    try:
        with client.websocket_connect(
            "/ws/probe?connection_id=bad", headers={"origin": "https://evil.test"}
        ) as socket:
            socket.receive_json()
    except WebSocketDisconnect as exc:
        assert exc.code == 4403
    else:
        raise AssertionError("disallowed origin connected")

