# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
from typing import Any
from urllib.parse import parse_qs, quote, unquote, urlsplit

import httpx2
from soar_sdk.auth import StaticTokenAuth
from soar_sdk.exceptions import ActionFailure, AssetMisconfiguration


MAX_PAGES = 1000
MAX_RESULT_LIMIT = 10_000
RESULT_LIMIT_DESCRIPTION = f"Maximum number of results to return, from 1 to {MAX_RESULT_LIMIT:,}."
API_PREFIX = "/api/v1"


class OktaError(ActionFailure):
    """An error communicating with the Okta Management API."""


def path_id(value: str) -> str:
    if not value.strip() or value.strip() in (".", ".."):
        raise OktaError("An Okta resource identifier must be non-empty.")
    return quote(value, safe="")


def resource_path(body: dict, relation: str) -> str | None:
    links = body.get("_links")
    link = links.get(relation) if isinstance(links, dict) else None
    href = link.get("href") if isinstance(link, dict) else None
    if not isinstance(href, str) or not href:
        return None
    # Send only the path and query from Okta's link to the configured asset.
    try:
        target = urlsplit(href)
    except ValueError as exc:
        raise OktaError("Okta returned an invalid API link.") from exc
    if not target.path.startswith(f"{API_PREFIX}/") or target.fragment:
        raise OktaError("Okta returned an invalid API link.")
    endpoint = target.path.removeprefix(API_PREFIX)
    return f"{endpoint}?{target.query}" if target.query else endpoint


def _checked_api_path(endpoint: str) -> str:
    try:
        target = urlsplit(endpoint)
    except ValueError as exc:
        raise OktaError("Use a relative Okta Management API endpoint.") from exc
    decoded_path = unquote(target.path)
    if (
        not endpoint.startswith("/")
        or endpoint.startswith("//")
        or target.scheme
        or target.netloc
        or "#" in endpoint
        or "\\" in decoded_path
        or any(character.isspace() or ord(character) < 32 for character in endpoint)
        or set(decoded_path.split("/")).intersection({".", ".."})
    ):
        raise OktaError("Use a relative Okta Management API endpoint.")
    if target.path == API_PREFIX or target.path.startswith(f"{API_PREFIX}/"):
        return endpoint
    return f"{API_PREFIX}{endpoint}"


class OktaClient:
    def __init__(self, base_url: str, api_key: str, verify: bool, app_version: str, *, timeout: int = 30):
        try:
            url = urlsplit(base_url.strip())
            _ = url.port
        except ValueError as exc:
            raise AssetMisconfiguration("Enter a valid Okta HTTPS organization URL.") from exc
        if (
            url.scheme != "https"
            or not url.hostname
            or url.username is not None
            or url.password is not None
            or url.path.rstrip("/")
            or url.query
            or url.fragment
            or any(c.isspace() or c == "\\" for c in url.netloc)
        ):
            raise AssetMisconfiguration("Enter the Okta organization's HTTPS URL without credentials, path, query or fragment.")
        if not api_key or not api_key.isascii() or any(c.isspace() or not c.isprintable() for c in api_key):
            raise AssetMisconfiguration("Enter a valid Okta API token.")
        self._client = httpx2.Client(
            base_url=f"https://{url.netloc}",
            auth=StaticTokenAuth(api_key, token_type="SSWS"),
            headers={"Accept": "application/json", "Content-Type": "application/json", "User-Agent": f"SplunkPhantom/{app_version}"},
            verify=verify,
            timeout=timeout,
            follow_redirects=False,
        )

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self._client.close()

    def request(self, method: str, endpoint: str, **kwargs) -> httpx2.Response:
        path = _checked_api_path(endpoint)
        try:
            return self._client.request(method, path, **kwargs)
        except (httpx2.HTTPError, httpx2.InvalidURL, ValueError) as exc:
            raise OktaError(f"Error connecting to Okta ({type(exc).__name__}).") from exc

    @staticmethod
    def read_json(response: httpx2.Response) -> Any:
        if not response.is_success:
            message = f"Error from server. Status Code: {response.status_code}"
            try:
                error = response.json()
            except ValueError:
                error = None
            if isinstance(error, dict):
                summary = error.get("errorSummary")
                if isinstance(summary, str):
                    message += f". Data from server: {summary}"
                causes = error.get("errorCauses")
                if isinstance(causes, list) and causes and isinstance(causes[0], dict):
                    cause = causes[0].get("errorSummary")
                    if isinstance(cause, str):
                        message += f". Error Causes: {cause}"
            raise OktaError(message)
        if not response.content:
            return {}
        try:
            return response.json()
        except ValueError as exc:
            raise OktaError(f"Okta returned an invalid JSON response (HTTP {response.status_code}).") from exc

    def get_json(self, endpoint: str, *, method: str = "GET", **kwargs) -> Any:
        return self.read_json(self.request(method, endpoint, **kwargs))

    def get_object(self, endpoint: str, *, method: str = "GET", **kwargs) -> dict:
        response = self.get_json(endpoint, method=method, **kwargs)
        if not isinstance(response, dict):
            raise OktaError("Expected an object in the Okta response.")
        return response

    def paginate(self, endpoint: str, limit: int | None = None, *, limit_per_page: int | None = None, **params) -> list[dict]:
        params = {key: value for key, value in params.items() if value is not None and value != ""}
        if limit_per_page is not None:
            params["limit"] = limit_per_page
        results = []
        seen_cursors = set()
        for _ in range(MAX_PAGES):
            response = self.request("GET", endpoint, params=params)
            rows = object_rows(self.read_json(response))
            results.extend(rows if limit is None else rows[: limit - len(results)])
            if limit is not None and len(results) >= limit:
                return results
            next_link = response.links.get("next")
            if not next_link:
                return results
            try:
                cursors = parse_qs(urlsplit(next_link["url"]).query).get("after", [])
            except ValueError as exc:
                raise OktaError("Okta returned an invalid pagination link.") from exc
            if len(cursors) != 1 or cursors[0] in seen_cursors:
                raise OktaError("Okta returned a missing or repeated pagination cursor.")
            params["after"] = cursors[0]
            seen_cursors.add(cursors[0])
        raise OktaError(f"Server kept indicating more pages; aborted pagination after {MAX_PAGES} pages")


def object_rows(response: Any, *, allow_object: bool = False) -> list[dict]:
    if allow_object and isinstance(response, dict):
        return [response]
    if not isinstance(response, list) or any(not isinstance(row, dict) for row in response):
        raise OktaError("Expected a list of objects in the Okta response.")
    return response


def result_limit(limit: float | None) -> int | None:
    if limit is None:
        return None
    if not (1 <= limit <= MAX_RESULT_LIMIT) or not limit.is_integer():
        raise OktaError(f"The 'limit' action parameter must be a whole number from 1 to {MAX_RESULT_LIMIT:,}.")
    return int(limit)


def validate_choice(value: str, options: tuple[str, ...], name: str) -> None:
    if value not in options:
        raise OktaError(f"Please provide valid input from {list(options)} in '{name}' action parameter")


def redact_idp_credentials(value) -> None:
    # Okta can include the provider client's secret in Management API results.
    for row in value if isinstance(value, list) else [value]:
        credentials = row
        for name in ("protocol", "credentials", "client"):
            credentials = credentials.get(name) if isinstance(credentials, dict) else None
        if isinstance(credentials, dict):
            credentials.pop("client_secret", None)
            credentials.pop("clientSecret", None)
