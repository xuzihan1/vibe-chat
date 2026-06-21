from fastapi.testclient import TestClient

from test_match_api import payload


ORIGIN = {"origin": "http://localhost:3000"}


def test_two_client_chat_order_dedup_and_cleanup(client: TestClient):
    client.post("/v1/matches/join", json=payload("one"))
    session_id = client.post("/v1/matches/join", json=payload("two")).json()["target_id"]
    with client.websocket_connect(f"/ws/chat?session_id={session_id}&participant_id=one", headers=ORIGIN) as one:
        one.receive_json()  # joined broadcast
        assert one.receive_json()["type"] == "chat_ready"
        with client.websocket_connect(f"/ws/chat?session_id={session_id}&participant_id=two", headers=ORIGIN) as two:
            assert one.receive_json()["type"] == "member_joined"
            two.receive_json()
            assert two.receive_json()["type"] == "chat_ready"
            one.send_json({"type": "send_message", "command_id": "m1", "payload": {"text": "hello"}})
            assert one.receive_json()["sequence"] == 1
            assert two.receive_json()["sequence"] == 1
            one.send_json({"type": "send_message", "command_id": "m1", "payload": {"text": "hello"}})
            assert one.receive_json()["code"] == "DUPLICATE_COMMAND"
        assert one.receive_json()["type"] == "member_left"
        one.send_json({"type": "send_message", "command_id": "m2", "payload": {"text": "blocked"}})
        assert one.receive_json()["code"] == "CHAT_ENDED"
    assert client.app.state.store.chat_message_count(session_id) == 0
