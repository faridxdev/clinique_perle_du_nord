from django.contrib.auth.decorators import user_passes_test
from django.http import HttpResponseForbidden

def role_required(roles):
    def decorator(view_func):
        @user_passes_test(lambda u: u.role in roles)
        def wrapper(request, *args, **kwargs):
            if request.user.role not in roles:
                return HttpResponseForbidden("Accès refusé")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator