class AppStore:
    def __init__(self):
        self.token_type = None
        self.access_token = None
        self.user = None

    def set_auth(self, access_token, token_type):
        self.access_token = access_token
        self.token_type = token_type

    def set_user(self, user):
        self.user = user

    def logout(self):
        self.token_type = None
        self.access_token = None


store = AppStore()