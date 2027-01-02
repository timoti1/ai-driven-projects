import logging, datetime
class AccessGatewayFilter:
    def __init__(self):
        self.current_user=None
    def filter(self, request):
        try:
            path=request.get('path',''); method=request.get('method','')
            if self.is_start_with(path):
                user=self.get_jwt_user(request)
                if user: self.set_current_user_info_and_log(user)
                return True
            return path=='/login' and method=='POST'
        except Exception: return False
    def is_start_with(self, request_uri):
        return isinstance(request_uri,str) and (request_uri.startswith('/api') or request_uri.startswith('/login'))
    def get_jwt_user(self, request):
        try:
            auth=request.get('headers',{}).get('Authorization')
            if isinstance(auth,dict) and 'user' in auth: return {'user': auth['user']}
            return None
        except Exception: return None
    def set_current_user_info_and_log(self, user):
        self.current_user=user
        logging.info(user)
