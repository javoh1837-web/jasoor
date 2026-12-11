def test_chat_index(client):
    assert client.get("/chat/").status_code == 200
