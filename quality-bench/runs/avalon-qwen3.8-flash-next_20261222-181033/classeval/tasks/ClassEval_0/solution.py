import logging
import datetime


class AccessGatewayFilter:
    """
    This class is a filter used for accessing gateway filtering, primarily for authentication and access log recording.
    """

    def __init__(self):
        self.log = logging.getLogger(self.__class__.__name__)
        self.current_user_info = None
        self.access_log = []
        self.allowed_prefixes = ['/api', '/login']

    def filter(self, request):
        """
        Filter the incoming request based on certain rules and conditions.
        :param request: dict, the incoming request details
        :return: bool, True if the request is allowed, False otherwise
        >>> filter = AccessGatewayFilter()
        >>> filter.filter({'path': '/login', 'method': 'POST'})
        True

        """
        if not isinstance(request, dict):
            return False

        request_uri = request.get('path', request.get('uri', '')) or ''

        if not self.is_start_with(request_uri):
            self.log.warning('Access denied for uri %s', request_uri)
            return False

        # Login requests are always allowed through the gateway.
        if request_uri.startswith('/login'):
            user = self.get_jwt_user(request)
            if user is not None:
                self.set_current_user_info_and_log(user)
            return True

        user = self.get_jwt_user(request)
        if user is None:
            self.log.warning('Access denied, no valid user information for %s', request_uri)
            return False

        self.set_current_user_info_and_log(user)
        return True

    def is_start_with(self, request_uri):
        """
        Check if the request URI starts with certain prefixes.
        Currently, the prefixes being checked are "/api" and "/login".
        :param request_uri: str, the URI of the request
        :return: bool, True if the URI starts with certain prefixes, False otherwise
        >>> filter = AccessGatewayFilter()
        >>> filter.is_start_with('/api/data')
        True

        """
        if not isinstance(request_uri, str):
            return False
        return request_uri.startswith('/api') or request_uri.startswith('/login')

    def get_jwt_user(self, request):
        """
        Get the user information from the JWT token in the request.
        :param request: dict, the incoming request details
        :return: dict or None, the user information if the token is valid, None otherwise
        >>> filter = AccessGatewayFilter()
        >>> filter.get_jwt_user({'headers': {'Authorization': {'user': {'name': 'user1'}, 'jwt': 'user1'+str(datetime.date.today())}}})
        {'user': {'name': 'user1'}

        """
        if not isinstance(request, dict):
            return None

        headers = request.get('headers') or {}
        if not isinstance(headers, dict):
            return None
        auth = headers.get('Authorization') or headers.get('authorization')
        if not isinstance(auth, dict):
            return None

        user = auth.get('user')
        jwt = auth.get('jwt')
        if user is None or jwt is None:
            return None

        name = ''
        if isinstance(user, dict):
            name = user.get('name', '') or ''

        today = str(datetime.date.today())
        if jwt != str(name) + today:
            return None

        return {'user': user}

    def set_current_user_info_and_log(self, user):
        """
        Set the current user information and log the access.
        :param user: dict, the user information
        :return: None
        >>> filter = AccessGatewayFilter()
        >>> user = {'name': 'user1', 'address': '127.0.0.1'}
        >>> filter.set_current_user_info_and_log(user)

        """
        self.current_user_info = user
        timestamp = datetime.datetime.now()
        message = 'Access granted to user {} at {}'.format(user, timestamp)
        self.access_log.append(message)
        self.log.info(message)
        return None
