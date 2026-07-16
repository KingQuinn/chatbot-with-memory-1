from unittest.mock import patch


def test_chat_returns_reply(client):
    with patch("app.main.generate_reply", return_value="Hi there!") as mock_generate, \
         patch("app.main.recall", return_value="") as mock_recall, \
         patch("app.main.remember") as mock_remember:

        response = client.post(
            "/chat",
            json={"user_id": "test_user", "message": "Hello"},
        )

    assert response.status_code == 200
    assert response.json() == {"reply": "Hi there!"}

    mock_recall.assert_called_once_with("test_user", "Hello")
    mock_generate.assert_called_once()
    mock_remember.assert_called_once_with("test_user", "Hello", "Hi there!")


def test_chat_includes_memory_context(client):
    with patch("app.main.generate_reply", return_value="ok") as mock_generate, \
        patch("app.main.recall", return_value="- likes coffee"), \
        patch("app.main.remember"):

        client.post("/chat", json={"user_id": "u1", "message": "what do I like?"})

    system_prompt_used = mock_generate.call_args[0][0]
    assert "likes coffee" in system_prompt_used


def test_chat_missing_fields_returns_422(client):
    response = client.post("/chat", json={"message": "no user id"})
    assert response.status_code == 422