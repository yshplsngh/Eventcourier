from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView, set_rollback

from .errors import ServiceError


class ModelAPIView(APIView):
    """Base class for every API view in the project.

    - Protected by default: JWT authentication comes from REST_FRAMEWORK in
      settings, and IsAuthenticated is set here. A public view opts out with
      `authentication_classes = ()` and `permission_classes = (AllowAny,)`.
    - Turns ServiceError (raised by services) into a JSON error response.
    - Rolls back the request's database writes whenever the final response is an
      error (status >= 400), whether a view returned it or an exception caused it.
    """

    permission_classes = (IsAuthenticated,)

    def dispatch(self, request, *args, **kwargs):
        # ATOMIC_REQUESTS only rolls back when an exception escapes. DRF turns
        # errors into normal responses, so mark the transaction for rollback
        # here, once, by looking at the final response.
        response = super().dispatch(request, *args, **kwargs)
        if response.status_code >= 400:
            set_rollback()
        return response

    # Override of APIView.handle_exception, called when a view raises.
    def handle_exception(self, exc):
        if isinstance(exc, ServiceError):
            body = {"msg": exc.message}
            return Response(body, status=exc.status_code)
        return super().handle_exception(exc)
