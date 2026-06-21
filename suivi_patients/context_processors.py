def notifications_context(request):
    if request.user.is_authenticated:
        unread_count = request.user.notification_set.filter(lu=False).count()
        return {'unread_notifications_count': unread_count}
    return {}