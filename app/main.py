from sys import exit
from requests import get, RequestException
from app.models.user_model import User
from app.store.store import store
from app.utils.get_user_details import get_user_details
from app.controllers.user_controller import user_details


def main() -> None:
    try:
        response = get("http://127.0.0.1:8000/users", timeout=10)
        response.raise_for_status()

        for item in response.json():
            User(item["id"], item["username"], item["email"])

        authenticated = get_user_details()

        if not authenticated:
            print("\nUnable to authenticate!")
            return

        user = authenticated["user"]
        access_token = authenticated["access_token"]
        token_type = authenticated["token_type"]

        store.set_auth(access_token, token_type)
        store.set_user(user)

        if user:
            user_details(user)

    except KeyboardInterrupt:
        exit("\nThanks for using Freechat!")

    except RequestException as error:
        exit(f"\nUnable to connect to the server: {error}")

    except Exception as error:
        exit(f"\nAn error occurred: {error}")


if __name__ == "__main__":
    main()
