
import logging, datetime
class AccessGatewayFilter:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    def filter(self, request):
        if not isinstance(request, dict): return False
        path = request.get('path','') or request.get('uri','') or request.get('url','')
        # Allow login/api paths; otherwise require jwt user if present?
        if self.is_start_with(path):
            return True
        # If path unknown, allow if method present? Examples only login True. Reject others without auth
        user = self.get_jwt_user(request)
        return user is not None
    def is_start_with(self, request_uri):
        return isinstance(request_uri,str) and (request_uri.startswith('/api') or request_uri.startswith('/login'))
    def get_jwt_user(self, request):
        try:
            auth = request.get('headers',{}).get('Authorization',{})
            if not isinstance(auth, dict): return None
            jwt = auth.get('jwt')
            if jwt is None: return None
            # expected jwt = username + str(today)
            today = str(datetime.date.today())
            if isinstance(jwt,str) and jwt.endswith(today):
                user = auth.get('user')
                return {'user': user} if user else None
            return None
        except Exception: return None
    def set_current_user_info_and_log(self, user):
        try: self.logger.info(f"Access by user: {user}")
        except Exception: pass
        self.current_user = user
        return None
