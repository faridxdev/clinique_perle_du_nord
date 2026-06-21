from django.contrib import messages

class HideMessagesInAdminMiddleware:
    """Consumes Django messages for requests to the admin interface so
    messages set earlier don't appear in the admin UI.

    It simply iterates the message storage (which consumes it) when the
    request path starts with '/admin'.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Call the next middleware/view first so messages from this request
        # (if any) are added; then consume them for admin paths before
        # template rendering.
        response = self.get_response(request)

        try:
            path = request.path or ''
        except Exception:
            path = ''

        if path.startswith('/admin'):
            # Consume any messages so admin templates don't show them
            list(messages.get_messages(request))

        return response
