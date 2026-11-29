
import uuid

import pytest
from playwright.sync_api import Page, expect


BASE_URL = "http://127.0.0.1:8000"


def create_test_account(page: Page):
    """Create a unique test account through the registration API."""

    unique_id = uuid.uuid4().hex[:10]

    account = {
        "username": f"testuser_{unique_id}",
        "email": f"test_{unique_id}@example.com",
        "password": "Password123!"
    }

    response = page.request.post(
        f"{BASE_URL}/register",
        data=account
    )

    assert response.status == 201

    return account


@pytest.mark.e2e
def test_hello_world(page: Page, fastapi_server):
    """Verify that the homepage displays the Hello World heading."""

    page.goto(BASE_URL)

    expect(page.locator("h1")).to_have_text("Hello World")


@pytest.mark.e2e
def test_calculator_add(page: Page, fastapi_server):
    """Verify that the calculator correctly adds two numbers."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("5")

    page.get_by_role("button", name="Add").click()

    expect(page.locator("#result")).to_contain_text("Result: 15")


@pytest.mark.e2e
def test_calculator_subtract(page: Page, fastapi_server):
    """Verify that the calculator correctly subtracts two numbers."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("5")

    page.get_by_role("button", name="Subtract").click()

    expect(page.locator("#result")).to_contain_text("Result: 5")


@pytest.mark.e2e
def test_calculator_multiply(page: Page, fastapi_server):
    """Verify that the calculator correctly multiplies two numbers."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("5")

    page.get_by_role("button", name="Multiply").click()

    expect(page.locator("#result")).to_contain_text("Result: 50")


@pytest.mark.e2e
def test_calculator_divide(page: Page, fastapi_server):
    """Verify that the calculator correctly divides two numbers."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("5")

    page.get_by_role("button", name="Divide").click()

    expect(page.locator("#result")).to_contain_text("Result: 2")


@pytest.mark.e2e
def test_calculator_divide_by_zero(page: Page, fastapi_server):
    """Verify that dividing by zero displays an error."""

    page.goto(BASE_URL)

    page.locator("#a").fill("10")
    page.locator("#b").fill("0")

    page.get_by_role("button", name="Divide").click()

    expect(page.locator("#result")).to_contain_text(
        "Error: Cannot divide by zero!"
    )


@pytest.mark.e2e
def test_user_registration(page: Page, fastapi_server):
    """Verify that a user can register successfully through the frontend."""

    unique_id = uuid.uuid4().hex[:10]

    page.goto(f"{BASE_URL}/register")

    page.locator("#username").fill(f"newuser_{unique_id}")
    page.locator("#email").fill(f"newuser_{unique_id}@example.com")
    page.locator("#password").fill("Password123!")
    page.locator("#confirmPassword").fill("Password123!")

    # Check whether the browser considers the registration form valid.
    form_status = page.locator("#registerForm").evaluate(
        """form => ({
            valid: form.checkValidity(),
            fields: Array.from(form.elements).map(element => ({
                id: element.id,
                valid: element.validity.valid,
                message: element.validationMessage
            }))
        })"""
    )

    print("FORM STATUS:", form_status)

    # Capture JavaScript errors from the registration page.
    page.on(
        "pageerror",
        lambda error: print("JAVASCRIPT ERROR:", error)
    )

    page.get_by_role("button", name="Register").click()

    print(
        "REGISTRATION MESSAGE:",
        page.locator("#message").inner_text()
    )

    expect(page.locator("#message")).to_contain_text(
        "Registration successful!"
    )

    access_token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert access_token is not None
    assert len(access_token) > 0


@pytest.mark.e2e
def test_user_login(page: Page, fastapi_server):
    """Verify login, JWT storage, and access to the protected profile."""

    account = create_test_account(page)

    page.goto(f"{BASE_URL}/login")

    page.locator("#email").fill(account["email"])
    page.locator("#password").fill(account["password"])

    page.get_by_role("button", name="Login").click()

    expect(page.locator("#message")).to_have_text(
        "Login successful!"
    )

    expect(page.locator("#profile")).to_be_visible()

    expect(page.locator("#username")).to_contain_text(
        account["username"]
    )

    expect(page.locator("#userEmail")).to_contain_text(
        account["email"]
    )

    access_token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert access_token is not None
    assert len(access_token) > 0


@pytest.mark.e2e
def test_registration_short_password(page: Page, fastapi_server):
    """Verify that the registration form rejects short passwords."""

    unique_id = uuid.uuid4().hex[:10]

    page.goto(f"{BASE_URL}/register")

    page.locator("#username").fill(f"shortuser_{unique_id}")
    page.locator("#email").fill(f"short_{unique_id}@example.com")
    page.locator("#password").fill("short")
    page.locator("#confirmPassword").fill("short")

    # The browser should reject a password shorter than eight characters.
    is_password_too_short = page.locator("#password").evaluate(
        "(element) => element.validity.tooShort"
    )

    assert is_password_too_short is True

    assert page.locator("#password").evaluate(
        "(element) => element.validationMessage"
    )


@pytest.mark.e2e
def test_user_login_wrong_password(page: Page, fastapi_server):
    """Verify that an incorrect password is rejected."""

    account = create_test_account(page)

    page.goto(f"{BASE_URL}/login")

    page.locator("#email").fill(account["email"])
    page.locator("#password").fill("WrongPassword123!")

    page.get_by_role("button", name="Login").click()

    expect(page.locator("#message")).to_contain_text(
        "Invalid email or password."
    )

    access_token = page.evaluate(
        "localStorage.getItem('access_token')"
    )

    assert access_token is None
