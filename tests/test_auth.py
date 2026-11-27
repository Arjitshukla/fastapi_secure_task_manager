
def test_register_user_successfully(client):
    """Verify that a new user can register successfully."""

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "StrongPass@123",
            "role": "user"
        }
    )

    # Registration should return HTTP 201.
    assert response.status_code == 201

    # Verify the returned user information.
    data = response.json()
    assert data["username"] == "testuser"
    assert data["email"] == "testuser@example.com"
    assert data["role"] == "user"

    # Password must not be exposed in the response.
    assert "password" not in data
    assert "password_hash" not in data




def test_duplicate_username_should_fail(client):
    """Verify that duplicate usernames are rejected."""

    user_data = {
        "username": "rahul01",
        "email": "rahul@example.com",
        "password": "StrongPass@123",
        "role": "user"
    }

    # Register the user for the first time.
    first_response = client.post(
        "/api/v1/auth/register",
        json=user_data
    )

    assert first_response.status_code == 201

    # Try registering again with the same username.
    duplicate_response = client.post(
        "/api/v1/auth/register",
        json={
            **user_data,
            "email": "another@example.com"
        }
    )

    # Duplicate username should return HTTP 409.
    assert duplicate_response.status_code == 409

    # Verify the standardized error code.
    assert duplicate_response.json()["error"]["code"] == "DUPLICATE_USERNAME"



def test_invalid_email_should_fail(client):
    """Verify that registration rejects invalid email addresses."""

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "emailuser",
            "email": "invalid-email",
            "password": "StrongPass@123",
            "role": "user"
        }
    )

    # Invalid email should return HTTP 422.
    assert response.status_code == 422

    # Verify the standardized validation error.
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"



def test_weak_password_should_fail(client):
    """Verify that passwords shorter than 8 characters are rejected."""

    response = client.post(
        "/api/v1/auth/register",
        json={
            "username": "weakuser",
            "email": "weak@example.com",
            "password": "12345",
            "role": "user"
        }
    )

    # Short password should return HTTP 422.
    assert response.status_code == 422

    # Verify the standardized validation error.
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"



def test_correct_login_returns_token(client):
    """Verify that valid credentials return an access token."""

    # Register a user before attempting login.
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "loginuser",
            "email": "login@example.com",
            "password": "StrongPass@123",
            "role": "user"
        }
    )

    # Login using correct credentials.
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "loginuser",
            "password": "StrongPass@123"
        }
    )

    # Successful login should return HTTP 200.
    assert response.status_code == 200

    data = response.json()

    # Verify that JWT token is returned.
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["expires_in"] > 0


def test_wrong_password_returns_401(client):
    """Verify that incorrect login credentials return HTTP 401."""

    # Register a user first.
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "wronguser",
            "email": "wrong@example.com",
            "password": "StrongPass@123",
            "role": "user"
        }
    )

    # Attempt login with an incorrect password.
    response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "wronguser",
            "password": "WrongPassword@123"
        }
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_auth_me_with_valid_token(client):
    """Verify that authenticated users can access their profile."""

    # Register a user.
    client.post(
        "/api/v1/auth/register",
        json={
            "username": "profileuser",
            "email": "profile@example.com",
            "password": "StrongPass@123",
            "role": "user"
        }
    )

    # Login and obtain the access token.
    login_response = client.post(
        "/api/v1/auth/login",
        json={
            "username": "profileuser",
            "password": "StrongPass@123"
        }
    )

    token = login_response.json()["access_token"]

    # Access the profile using the Bearer token.
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"}
    )

    assert response.status_code == 200
    assert response.json()["username"] == "profileuser"


def test_protected_endpoint_without_token_returns_401(client):
    """Verify that protected endpoints reject requests without a token."""

    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "MISSING_TOKEN"


