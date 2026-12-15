import re

from django.core import mail
from django.core.management import call_command
from django.urls import reverse

from accounts.models import User


def test_signup_and_login(db, client):
    password = "Testing-only-2026!"
    data = {
        "username": "alex", "display_name": "Алексей",
        "email": "alex@example.org",
        "password1": password, "password2": password,
    }
    assert client.post(reverse("signup"), data).url == reverse("registered")
    user = User.objects.get(username="alex")
    assert user.password != password and user.check_password(password)
    response = client.post(reverse("login"), {
        "username": user.username, "password": password,
    })
    assert response.url == reverse("journal:index")
    assert client.session["_auth_user_id"] == str(user.pk)
    assert client.post(reverse("logout")).url == "/"
    assert "_auth_user_id" not in client.session


def test_profile(client, owner, other):
    client.force_login(owner)
    url = reverse("profile")
    data = {"display_name": "Анна П.", "username": "changed",
            "email": other.email.upper()}
    assert "email" in client.post(url, data).context["form"].errors
    data["email"] = "new@example.org"
    assert client.post(url, data).url == url
    owner.refresh_from_db()
    assert owner.username == "anna"
    assert owner.display_name == data["display_name"]
    assert owner.email == data["email"]


def test_group(client, owner, ticket):
    call_command("setup_roles", owner.username)
    client.force_login(owner)
    assert client.get(reverse("profile")).context["active"] == 1


def test_password_flow(client, owner):
    owner.set_password("Start-2026-Example")
    owner.save()
    client.force_login(owner)
    result = client.post(reverse("password_change"), {
        "old_password": "Start-2026-Example",
        "new_password1": "Changed-2026-Example",
        "new_password2": "Changed-2026-Example",
    })
    assert result.url == reverse("password_change_done")
    owner.refresh_from_db()
    assert owner.check_password("Changed-2026-Example")
    client.logout()
    client.post(reverse("password_reset"), {"email": owner.email})
    assert mail.outbox[0].to == [owner.email]
    url = re.search(r"http://testserver(\S+)", mail.outbox[0].body)[1]
    form_url = client.get(url).url
    response = client.post(form_url, {
        "new_password1": "Recovered-2026-Example",
        "new_password2": "Recovered-2026-Example",
    })
    assert response.url == reverse("password_reset_complete")
    owner.refresh_from_db()
    assert owner.check_password("Recovered-2026-Example")
    assert not client.get(url).context["validlink"]
