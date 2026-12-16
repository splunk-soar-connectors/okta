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
import json
from urllib.parse import parse_qsl

from soar_sdk.action_results import MakeRequestOutput
from soar_sdk.params import MakeRequestParams, Param

from ..app import Asset, app, connect
from ..client import OktaError, redact_idp_credentials, validate_choice


HTTP_METHODS = ("GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS")
ALLOWED_HEADERS = {"accept", "content-type", "if-match", "if-none-match", "prefer"}


class OktaRequestParams(MakeRequestParams):
    http_method: str = Param(description="The HTTP method to use.", required=True, value_list=list(HTTP_METHODS))
    endpoint: str = Param(description="Relative Okta Management API path, such as /api/v1/users.", required=True)
    headers: str | None = Param(description="JSON object with Accept, Content-Type, If-Match, If-None-Match or Prefer header values.")
    body: str | None = Param(
        description='Request body sent as provided. For JSON, use double-quoted keys and strings, such as {"key": "value"}.'
    )
    verify_ssl: bool = Param(description="Verify the server certificate. Asset-level verification still applies.", default=True)


def request_headers(raw: str | None) -> dict[str, str]:
    if not raw:
        return {}
    try:
        headers = json.loads(raw)
    except ValueError as exc:
        raise OktaError("Headers must be a JSON object.") from exc
    if not isinstance(headers, dict) or any(
        name.lower() not in ALLOWED_HEADERS or not isinstance(value, str) for name, value in headers.items()
    ):
        raise OktaError("Use only the supported request headers, with string values.")
    return headers


def request_query(raw: str | None):
    if not raw:
        return None
    if raw.lstrip().startswith("{"):
        try:
            query = json.loads(raw)
        except ValueError as exc:
            raise OktaError("Query parameters must be a JSON object or a query string.") from exc
        if not isinstance(query, dict):
            raise OktaError("Query parameters must be a JSON object or a query string.")
        return query
    return parse_qsl(raw.removeprefix("?"), keep_blank_values=True)


@app.make_request()
def make_request(params: OktaRequestParams, asset: Asset) -> MakeRequestOutput:
    """Send a request to the Okta Management API on the configured organization."""
    validate_choice(params.http_method, HTTP_METHODS, "http_method")
    if params.verify_ssl is False and asset.verify_server_cert is not False:
        raise OktaError("Certificate verification is enabled by the asset.")
    timeout = params.timeout if params.timeout is not None else 30
    if timeout <= 0:
        raise OktaError("The timeout must be a positive number of seconds.")
    if params.query_parameters and "?" in params.endpoint:
        raise OktaError("Specify query parameters in the endpoint or the query parameters field.")
    query = request_query(params.query_parameters)
    with connect(asset, require_verification=params.verify_ssl, timeout=timeout) as client:
        response = client.request(
            params.http_method,
            params.endpoint,
            params=query,
            headers=request_headers(params.headers),
            content=params.body.encode("utf-8") if params.body else None,
        )
    body = response.text
    endpoint = response.request.url.path
    if (endpoint == "/api/v1/idps" or endpoint.startswith("/api/v1/idps/")) and response.content:
        # Fail closed if a successful IdP response cannot be checked for client secrets.
        try:
            payload = response.json()
        except ValueError as exc:
            if response.is_success:
                raise OktaError("Okta returned an invalid identity provider response.") from exc
        else:
            redact_idp_credentials(payload)
            body = json.dumps(payload, ensure_ascii=False)
    return MakeRequestOutput(status_code=response.status_code, response_body=body)
