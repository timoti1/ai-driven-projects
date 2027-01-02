import logging
import datetime


class AccessGatewayFilter:
    """Filter requests and record the authenticated user."""

    def __init__(self):
        self.current_user = None

    def filter(self, request):
        path = request.get('path', '')
        if path == '/login' and request.get('method') == 'POST':
            return True
        if not self.is_start_with(path):
            return False
        authorization = request.get('headers', {}).get('Authorization')
        if not authorization:
            return False
        user_info = self.get_jwt_user(request)
        if user_info is None:
            return False
        self.set_current_user_info_and_log(user_info.get('user', user_info))
        return True

    def is_start_with(self, request_uri):
        return request_uri.startswith(('/api', '/login'))

    def get_jwt_user(self, request):
        authorization = request.get('headers', {}).get('Authorization')
        if not authorization:
            return None
        user = authorization.get('user')
        token = authorization.get('jwt')
        if not isinstance(user, dict) or not token:
            return None
        name = user.get('name')
        if not isinstance(name, str) or not isinstance(token, str):
            return None
        today = str(datetime.date.today())
        if token != name + today:
            return None
        return {'user': user}

    def set_current_user_info_and_log(self, user):
        self.current_user = user
        logging.info('Access by user: %s', user)
