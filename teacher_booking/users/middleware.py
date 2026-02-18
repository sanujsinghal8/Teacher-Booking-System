from django.utils.deprecation import MiddlewareMixin

class JWTDebugMiddleware(MiddlewareMixin):
    def process_request(self, request):
        auth_header = request.headers.get("Authorization")

        print("---- JWT DEBUG ----")
        print("Authorization Header:", auth_header)
        print("request.user BEFORE view:", request.user)
        print("is_authenticated:", getattr(request.user, "is_authenticated", None))
        print("-------------------")