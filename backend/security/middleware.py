
from starlette.datastructures import MutableHeaders
from starlette.responses import JSONResponse


class SecurityHeadersMiddleware:

    def __init__(self, app):

        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":

            await self.app(scope, receive, send)
            return

        async def secure_send(message):

            if message["type"] == "http.response.start":

                headers = MutableHeaders(scope=message)

                headers["X-Content-Type-Options"] = "nosniff"
                headers["X-Frame-Options"] = "DENY"
                headers["Referrer-Policy"] = "no-referrer"
                headers["Cache-Control"] = "no-store"

                headers["Permissions-Policy"] = (
                    "camera=(), microphone=(), geolocation=()"
                )

            await send(message)

        await self.app(scope, receive, secure_send)


class RequestSizeMiddleware:

    def __init__(self, app, max_bytes: int):

        self.app = app
        self.max_bytes = max_bytes

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":

            await self.app(scope, receive, send)
            return

        if scope["method"] not in {"POST", "PUT", "PATCH"}:

            await self.app(scope, receive, send)
            return

        body = bytearray()

        while True:

            message = await receive()

            if message["type"] == "http.disconnect":
                return

            chunk = message.get("body", b"")

            if len(body) + len(chunk) > self.max_bytes:

                response = JSONResponse(
                    status_code=413,
                    content={
                        "detail": "Request body too large"
                    }
                )

                await response(scope, receive, send)
                return

            body.extend(chunk)

            if not message.get("more_body", False):
                break

        delivered = False

        async def replay_receive():

            nonlocal delivered

            if not delivered:

                delivered = True

                return {
                    "type": "http.request",
                    "body": bytes(body),
                    "more_body": False
                }

            return await receive()

        await self.app(scope, replay_receive, send)
