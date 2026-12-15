
import httpx


class SQLAgentError(Exception):
    pass


class SQLAgentClient:

    def __init__(
        self,
        token: str,
        base_url: str = "http://127.0.0.1:8000",
        timeout: float = 600.0
    ):

        self.client = httpx.Client(
            base_url=base_url.rstrip("/"),
            timeout=timeout,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type": "application/json"
            }
        )


    def _request(self, method, path, **kwargs):

        try:

            response = self.client.request(
                method,
                path,
                **kwargs
            )

            response.raise_for_status()

            return response.json()

        except httpx.HTTPStatusError as exc:

            raise SQLAgentError(
                f"API request failed: HTTP "
                f"{exc.response.status_code}"
            ) from exc

        except httpx.RequestError as exc:

            raise SQLAgentError(
                "Unable to communicate with SQLAgent"
            ) from exc


    def health(self):

        return self._request(
            "GET",
            "/api/v1/health"
        )


    def query(
        self,
        question: str,
        max_retries: int = 2,
        conversation_id: str | None = None
    ):

        return self._request(
            "POST",
            "/api/v1/query",
            json={
                "question": question,
                "max_retries": max_retries,
                "conversation_id": conversation_id
            }
        )


    def schema(self):

        return self._request(
            "GET",
            "/api/v1/schema"
        )


    def dashboard(self):

        return self._request(
            "GET",
            "/api/v1/dashboard"
        )


    def history(
        self,
        search: str = "",
        limit: int = 20,
        offset: int = 0
    ):

        return self._request(
            "GET",
            "/api/v1/history",
            params={
                "search": search,
                "limit": limit,
                "offset": offset
            }
        )


    def create_conversation(self, title: str):

        return self._request(
            "POST",
            "/api/v1/conversations",
            json={"title": title}
        )


    def submit_job(
        self,
        question: str,
        delay_seconds: int = 0,
        max_retries: int = 2
    ):

        return self._request(
            "POST",
            "/api/v1/jobs",
            json={
                "question": question,
                "delay_seconds": delay_seconds,
                "max_retries": max_retries
            }
        )


    def job_status(self, job_id: str):

        return self._request(
            "GET",
            f"/api/v1/jobs/{job_id}"
        )


    def save_query(
        self,
        title: str,
        question: str
    ):

        return self._request(
            "POST",
            "/api/v1/saved-queries",
            json={
                "title": title,
                "question": question
            }
        )


    def saved_queries(self):

        return self._request(
            "GET",
            "/api/v1/saved-queries"
        )


    def delete_saved_query(self, query_id: str):

        return self._request(
            "DELETE",
            f"/api/v1/saved-queries/{query_id}"
        )


    def audit_logs(self, limit=50, offset=0):

        return self._request(
            "GET",
            "/api/v1/audit-logs",
            params={
                "limit": limit,
                "offset": offset
            }
        )


    def close(self):

        self.client.close()


    def __enter__(self):

        return self


    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback
    ):

        self.close()
