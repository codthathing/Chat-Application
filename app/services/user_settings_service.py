from requests import patch, RequestException
from app.models.user_model import User
from app.store.store import store


BASE_URL = "http://127.0.0.1:8000"


def user_settings(user: User) -> None:
    while True:
        choice = input(f"\nUsername: {user.username}\nEmail: {user.email}\n\n1. Change username\n2. Update account email\n3. Back\n\n")

        match choice:
            case "1":
                update_username(user)
            case "2":
                update_email(user)
            case "3":
                return
            case _:
                print("\nOption not available!")

def update_username(user: User) -> None:
    new_username = input("\nEnter new username: ").strip()

    if not new_username:
        print("\nUsername cannot be empty.")
        return

    result = user.update_username(new_username)

    if result != "success":
        print(result)
        return

    try:
        response = patch(f"{BASE_URL}/users/username/{user.id}", json={"username": new_username,"u_id": user.id}, headers={"Authorization": f"{store.token_type} {store.access_token}"}, timeout=10)

        if not response.ok:
            print(f"\nUsername {new_username} not updated!")
            return

        print("\nUsername successfully changed!")

    except RequestException as error:
        print(f"\nUnable to update username: {error}")


def update_email(user: User) -> None:
    new_email = input("\nEnter new email: ").strip()

    if not new_email:
        print("\nEmail cannot be empty.")
        return

    result = user.update_email(new_email)

    if result != "success":
        print(result)
        return

    try:
        response = patch(f"{BASE_URL}/users/email/{user.id}", json={"email": new_email,"u_id": user.id,}, headers={"Authorization": f"{store.token_type} {store.access_token}"}, timeout=10)

        if not response.ok:
            print(f"\nEmail {new_email} not updated!")
            return

        print("\nEmail successfully changed!")

    except RequestException as error:
        print(f"\nUnable to update email: {error}")
