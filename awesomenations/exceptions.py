class HTTPError(Exception):
    """
    Exception raised when request status code is not `200` (Failed).
    """
    def __init__(
        self,
        status_code: int
    ):
        context: dict[int, str] = {
            400: "Bad Request",
            401: "Unauthorized",
            403: "Forbidden",
            404: "Not Found",
            408: "Request Timeout",
            409: "Conflict",
            429: "Too Many Requests",
            500: "Internal Server Error",
            502: "Bad Gateway",
            503: "Service Unavailable",
            504: "Gateway Timeout",
        }
        self.status_code: int = status_code
        super().__init__(f"{status_code} ({context.get(status_code, "?")})")

class DataError(Exception):
    """
    Exception to warn about data processing failures, such encoding or decoding errors.
    """
    def __init__(self, data_name: str, reason: str):
        message = f"Could not process [{data_name}]: {reason}"
        super().__init__(message)

class NotFound(Exception):
    ...

class NationNotFound(NotFound):
    ...

class RegionNotFound(NotFound):
    ...

if __name__ == "__main__":
    raise HTTPError(404)
