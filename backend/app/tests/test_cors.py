def test_cors_allows_the_frontend_origin(client):
    response = client.options(
        "/bills/",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"