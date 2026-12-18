class ServiceError(Exception):
    """Base class for errors raised by the service layer.

    Services stay free of HTTP: they raise this (or a subclass), and ModelAPIView
    turns it into a response using status_code and message.

    A one-off error can override anything at the raise site:
        raise ServiceError("Event not found.", status_code=404)
    """

    status_code = 400
    message = "Something went wrong."

    def __init__(self, message=None, *, status_code=None):
        self.message = message or self.message
        self.status_code = status_code or self.status_code
        super().__init__(self.message)


class AuthenticationFailed(ServiceError):
    """The caller's proof of identity (a token, a login code) was rejected."""

    status_code = 401
    message = "Authentication failed."


class ExternalServiceError(ServiceError):
    """Something we depend on (Google, a payment API, ...) failed or sent nonsense."""

    status_code = 502
    message = "An external service did not respond correctly."
