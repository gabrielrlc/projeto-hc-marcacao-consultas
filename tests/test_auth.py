# tests/test_auth.py

def test_login_mock_success(client):
    """
    Testa o login com credenciais de mock válidas (admin / admin).
    """
    response = client.post(
        "/api/login",
        data={"username": "admin", "password": "admin"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_mock_invalid_credentials(client):
    """
    Testa o login com credenciais inválidas.
    """
    response = client.post(
        "/api/login",
        data={"username": "invalid_user", "password": "wrong_password"}
    )
    assert response.status_code == 401
    data = response.json()
    assert "detail" in data

def test_read_users_me_with_token(client):
    """
    Testa a rota /api/users/me enviando um token de acesso válido.
    """
    # 1. Faz login para obter o token
    login_response = client.post(
        "/api/login",
        data={"username": "admin", "password": "admin"}
    )
    token = login_response.json()["access_token"]

    # 2. Chama a rota /api/users/me enviando o Header Authorization
    headers = {"Authorization": f"Bearer {token}"}
    me_response = client.get("/api/users/me", headers=headers)
    
    assert me_response.status_code == 200
    user_data = me_response.json()
    assert user_data["username"] == "admin"


def test_login_mock_todos_os_perfis(client):
    """
    Testa o login com uma conta mock para cada perfil RBAC.
    """
    from src.auth.rbac import resolver_perfis

    contas_esperadas = [
        ("admin", "admin", "ADMINISTRADOR"),
        ("gestor", "gestor", "GESTOR_CENTRAL"),
        ("marcador", "marcador", "MARCADOR"),
        ("consulta", "consulta", "CONSULTA"),
    ]
    for username, password, perfil_esperado in contas_esperadas:
        login_response = client.post(
            "/api/login",
            data={"username": username, "password": password},
        )
        assert login_response.status_code == 200
        token = login_response.json()["access_token"]
        me_response = client.get(
            "/api/users/me",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert me_response.status_code == 200
        user_data = me_response.json()
        assert user_data["username"] == username
        assert perfil_esperado in resolver_perfis(user_data["groups"])
