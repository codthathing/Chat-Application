from sys import exit
from app.models.user_model import User
from app.controllers.friends_controller import friends_controller
from app.controllers.groups_controller import groups_controller
from app.services.user_settings_service import user_settings


def user_details(user_profile: User) -> None:
    while True:
        choice = input(f"\nUsername: {user_profile.username}\nEmail: {user_profile.email}\n\n1. View friends list\n2. Add a new friend\n3. Create a group\n4. View group list\n5. User settings\n6. Log out\n\n")

        match choice:
            case "1":
                friends_controller(user_profile)
            case "2":
                friends_controller(user_profile, start_action="add")
            case "3":
                groups_controller(user_profile, start_action="create")
            case "4":
                groups_controller(user_profile)
            case "5":
                user_settings(user_profile)
            case "6":
                exit("\nThanks for using Freechat!")
            case _:
                print("\nOption not available!")