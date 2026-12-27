"""After sign-in the app only goes to its own pages (security report, S6)."""

import pytest
from conftest import CONSULTANT, PASSWORD


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("/actions/1", "/actions/1"),
        ("//evil.test", "/"),
        ("https://evil.test", "/"),
        ("/\t/evil.test", "/"),  # browsers drop tabs and line breaks
        ("/\n/evil.test", "/"),
        ("/\\evil.test", "/"),  # browsers read a backslash as a slash
    ],
)
def test_sign_in_never_leaves_the_app(client, target, expected):
    client.get("/login")
    with client.session_transaction() as s:
        token = s["csrf"]
    response = client.post(
        "/login",
        query_string={"next": target},
        data={"csrf_token": token, "email": f"user{CONSULTANT}@test.example", "password": PASSWORD},
    )
    assert response.status_code == 302
    assert response.headers["Location"] == expected
