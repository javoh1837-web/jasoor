# def test_chat_index(client):
#     assert client.get("/chat/").status_code == 200


def test_chat_requires_login(client):
    response = client.get("/chat/")
    assert response.status_code == 302
    assert "/accounts/login" in response.headers["Location"]
