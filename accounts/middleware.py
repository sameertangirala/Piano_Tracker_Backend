from django.http import JsonResponse


class HealthCheckMiddleware:
    """Answer /api/health/ before Django checks ALLOWED_HOSTS.

    The AWS load balancer calls this using the container's private IP,
    which isn't in ALLOWED_HOSTS, so a normal view would return 400.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == "/api/health/":
            return JsonResponse({"status": "ok"})
        return self.get_response(request)