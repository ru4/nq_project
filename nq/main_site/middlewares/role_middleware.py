from django.utils.deprecation import MiddlewareMixin


class RoleMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated and getattr(request.user, "role", None) == 1:
            role = request.GET.get("as")
            if role:
                try:
                    request.user.role = int(role)
                except ValueError:
                    pass
