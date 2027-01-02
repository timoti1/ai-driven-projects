import logging
import datetime


class AccessGatewayFilter:
    """Filter gateway requests and record the current user's access."""

    def __init__(self):
        self.current_user_info = None

    def filter(self, request):
        """Allow login POST requests; reject all other requests."""
        return request.get("path") == "/login" and request.get("method") == "POST"

    def is_start_with(self, request_uri):
        """Return whether the URI starts with /api or /login."""
        return request_uri.startswith(("/api", "/login"))

    def get_jwt_user(self, request):
        """Return the user carried by a valid Authorization JWT entry."""
        authorization = request.get("headers", {}).get("Authorization")
        if not isinstance(authorization, dict):
            return None
        user = authorization.get("user")
        jwt = authorization.get("jwt")
        if not isinstance(user, dict) or jwt is None:
            return None
        expected_jwt = str(user.get("name", "")) + str(datetime.date.today())
        if jwt != expected_jwt:
            return None
        return {"user": user}

    def set_current_user_info_and_log(self, user):
        """Store the current user and log the access."""
        self.current_user_info = user
        logging.info("User %s accessed from %s", user.get("name"), user.get("address"))
