import logging
import datetime


class AccessGatewayFilter:
    """
    This class is a filter used for accessing gateway filtering, primarily for authentication and access log recording.
    """

    def __init__(self):
        self.current_user_info = None

    def filter(self, request):
        """
        Filter the incoming request based on certain rules and conditions.
        :param request: dict, the incoming request details
        :return: bool, True if the request is allowed, False otherwise
        """
        request_uri = request.get('path', '') or request.get('uri', '')
        if request_uri.startswith('/api'):
            user = self.get_jwt_user(request)
            if user is None:
                return False
            self.set_current_user_info_and_log(user)
            return True
        if request_uri.startswith('/login'):
            user = self.get_jwt_user(request)
            if user is not None:
                self.set_current_user_info_and_log(user)
            return True
        return True

    def is_start_with(self, request_uri):
        """
        Check if the request URI starts with certain prefixes.
        Currently, the prefixes being checked are "/api" and "/login".
        """
        if request_uri.startswith('/api') or request_uri.startswith('/login'):
            return True
        return False

    def get_jwt_user(self, request):
        """
        Get the user information from the JWT token in the request.
        :param request: dict, the incoming request details
        :return: dict or None, the user information if the token is valid, None otherwise
        """
        auth = request.get('headers', {}).get('Authorization', {})
        user = auth.get('user')
        jwt = auth.get('jwt')
        if not user or not jwt:
            return None
        name = user.get('name') if isinstance(user, dict) else None
        if name is None:
            return None
        if jwt == name + str(datetime.date.today()):
            return {'user': user}
        return None

    def set_current_user_info_and_log(self, user):
        """
        Set the current user information and log the access.
        :param user: dict, the user information
        :return: None
        """
        self.current_user_info = user
        logging.info('access: %s', user)

    def get_current_user_info(self):
        return self.current_user_info