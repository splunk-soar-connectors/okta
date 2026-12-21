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
import subprocess
import sys
from importlib.metadata import version
from unittest.mock import Mock

import httpx2
import pytest

from src.app import Asset, app
from src.client import OktaClient


@pytest.fixture
def run_action(monkeypatch):
    results = []
    monkeypatch.setattr(app.actions_manager, "add_result", results.append)
    asset = Asset(base_url="https://example.okta.com", api_key="test-key")

    def run(identifier, **arguments):
        action = app.get_actions()[identifier]
        action(action.params_class.model_validate(arguments), asset=asset)
        return results[-1]

    return run


@pytest.fixture
def okta_request(monkeypatch):
    request = Mock(spec=OktaClient.request)
    monkeypatch.setattr(OktaClient, "request", request)
    return request


def test_duplicate_group_uses_an_independent_result(run_action, okta_request):
    okta_request.side_effect = [
        httpx2.Response(200, json={"id": "new-group", "objectClass": ["okta:user_group"]}),
        httpx2.Response(400, json={"errorSummary": "An object with this field already exists in the current organization"}),
    ]
    created = run_action("add_group", name="new", description="New group")
    duplicate = run_action("add_group", name="existing", description="Existing group")

    assert created.get_summary()["group_id"] == "new-group"
    assert created.get_data()[0]["objectClass"] == ["okta:user_group"]
    assert duplicate.get_status()
    assert duplicate.get_message() == "Group already added to organization"
    assert not duplicate.get_summary()
    assert duplicate.get_data() == []


def test_provider_view_is_the_only_custom_view_and_loads_cold():
    paths = [f"src.{action.meta.model_dump()['render']['view']}" for action in app.get_actions().values() if action.meta.view_handler]
    assert paths == ["src.views.display_identity_providers"]
    script = """
import src

assert callable(src.views.display_identity_providers)
"""
    subprocess.run([sys.executable, "-c", script], check=True)


@pytest.mark.parametrize(
    ("identifier", "expected"),
    [
        ("add_group", [("ID", "id"), ("Name", "profile.name"), ("Description", "profile.description"), ("Type", "type"), ("Message", None)]),
        ("get_group", [("Name", "profile.name"), ("Description", "profile.description"), ("Type", "type"), ("ID", "id")]),
        (
            "get_user",
            [
                ("Status", "status"),
                ("Display Name", "profile.displayName"),
                ("Title", "profile.title"),
                ("First Name", "profile.firstName"),
                ("Last Name", "profile.lastName"),
                ("Email", "profile.email"),
                ("ID", "id"),
            ],
        ),
        ("list_user_groups", [("ID", "id"), ("Name", "profile.name"), ("Description", "profile.description"), ("Type", "type")]),
        (
            "list_users",
            [
                ("Status", "status"),
                ("First Name", "profile.firstName"),
                ("Last Name", "profile.lastName"),
                ("User ID", "id"),
                ("Last Login", "lastLogin"),
            ],
        ),
        ("set_password", [("ID", "id"), ("First Name", "profile.firstName"), ("Last Name", "profile.lastName"), ("Email", "profile.email")]),
    ],
)
def test_simple_actions_register_native_tables(identifier, expected):
    manifest = app.get_actions()[identifier].meta.model_dump()
    assert manifest["render"] == {"type": "table"}
    fields = sorted((field for field in manifest["output"] if "column_name" in field), key=lambda field: field["column_order"])
    assert [(field["column_name"], field["data_path"]) for field in fields] == [
        (label, f"action_result.data.*.{path}" if path else "action_result.message") for label, path in expected
    ]
    id_columns = [field for field in fields if field["data_path"] == "action_result.data.*.id"]
    expected_cef = "okta group id" if "group" in identifier else "okta user id"
    assert id_columns[0]["contains"] == [expected_cef]


@pytest.mark.parametrize(
    ("identifier", "field", "label", "order"),
    [
        ("clear_user_sessions", "message", "Message", 1),
        ("disable_user", "message", "Message", 1),
        ("enable_user", "message", "Message", 1),
        ("unassign_role", "message", "Message", 2),
        ("add_group_user", "status", "Status", 4),
        ("remove_group_user", "status", "Status", 4),
    ],
)
def test_native_table_uses_existing_result_fields(identifier, field, label, order):
    fields = app.get_actions()[identifier].meta.model_dump()["output"]
    [column] = [item for item in fields if item.get("column_name") == label]
    assert column["data_path"] == f"action_result.{field}"
    assert column["column_order"] == order


@pytest.mark.parametrize("status", ["SUSPENDED", "DEPROVISIONED"])
def test_disable_user_does_not_revoke_access_for_already_disabled_user(run_action, okta_request, status):
    okta_request.side_effect = [
        httpx2.Response(403, json={"errorSummary": "Cannot suspend a user that is not active"}),
        httpx2.Response(200, json={"status": status}),
    ]
    result = run_action("disable_user", id="example-user")

    assert result.get_status()
    assert result.get_summary()["user_status"] == status
    assert [call.args[0] for call in okta_request.call_args_list] == ["POST", "GET"]


def test_disable_user_reports_failed_revocation_and_clear_sessions_can_retry(run_action, okta_request):
    okta_request.side_effect = [
        httpx2.Response(200, json={"status": "SUSPENDED"}),
        httpx2.Response(403),
        httpx2.Response(204),
    ]
    failed = run_action("disable_user", id="example-user")
    assert not failed.get_status()
    assert "Run Clear User Sessions" in failed.get_message()

    retried = run_action("clear_user_sessions", id="example-user")
    assert retried.get_status()
    for request in okta_request.call_args_list[1:]:
        assert request.args == ("DELETE", "/users/example-user/sessions")
        assert request.kwargs["params"] == {"oauthTokens": True}

    if failed.get_param() == {} and version("splunk-soar-sdk") == "10.1.1":
        pytest.xfail("SDK 10.1.1 drops ActionFailure parameters. Fixed by SDK PR #291.")
    assert failed.get_param()["id"] == "example-user"


def test_get_user_groups_reads_all_pages(run_action, okta_request):
    okta_request.side_effect = [
        httpx2.Response(
            200, json=[{"id": "group-one"}], headers={"Link": '<https://example.okta.com/api/v1/users/u/groups?after=next>; rel="next"'}
        ),
        httpx2.Response(200, json=[{"id": "group-two"}]),
    ]

    result = run_action("get_user_groups", user_id="u")

    assert result.get_summary()["total_groups"] == 2
    assert [row["id"] for row in result.get_data()] == ["group-one", "group-two"]
    assert okta_request.call_args.kwargs["params"] == {"after": "next"}


@pytest.mark.parametrize(
    ("identifier", "endpoint"),
    [("list_users", "/users"), ("list_user_groups", "/groups"), ("list_providers", "/idps")],
)
@pytest.mark.parametrize("arguments", [{}, {"limit": 1}, {"limit": 9999}, {"limit": 10000}, {"limit": "10000"}])
def test_paged_actions_accept_supported_result_limits(run_action, okta_request, identifier, endpoint, arguments):
    okta_request.return_value = httpx2.Response(200, json=[{"id": "example-item"}])

    result = run_action(identifier, **arguments)

    assert result.get_status()
    assert [row["id"] for row in result.get_data()] == ["example-item"]
    okta_request.assert_called_once()
    assert okta_request.call_args.args == ("GET", endpoint)
    assert okta_request.call_args.kwargs == {"params": {"limit": 200}}


def test_pagination_stops_at_the_maximum_requested_limit(run_action, okta_request):
    okta_request.side_effect = [
        httpx2.Response(
            200,
            json=[{"id": str(index)} for index in range(start, start + 200)],
            headers={"Link": f'<https://example.okta.com/api/v1/users?after={start + 200}>; rel="next"'},
        )
        for start in range(0, 10_000, 200)
    ]

    result = run_action("list_users", limit=10_000)

    assert result.get_status()
    assert len(result.get_data()) == 10_000
    assert result.get_data()[-1]["id"] == "9999"
    assert okta_request.call_count == 50


@pytest.mark.parametrize("identifier", ["list_users", "list_user_groups", "list_providers"])
@pytest.mark.parametrize("limit", [0, -1, 1.5, 10001, "1e+32"])
def test_paged_actions_reject_invalid_result_limits(run_action, okta_request, identifier, limit):
    result = run_action(identifier, limit=limit)

    assert not result.get_status()
    assert result.get_message().endswith("The 'limit' action parameter must be a whole number from 1 to 10,000.")
    okta_request.assert_not_called()


def test_sdk_failure_retains_group_id(run_action, okta_request):
    okta_request.return_value = httpx2.Response(403, json={"errorSummary": "Synthetic denial"})

    result = run_action("get_group", group_id="example-group")

    assert not result.get_status()
    assert "Synthetic denial" in result.get_message()
    if result.get_param() == {} and version("splunk-soar-sdk") == "10.1.1":
        pytest.xfail("SDK 10.1.1 drops ActionFailure parameters. Fixed by SDK PR #291.")
    assert result.get_param() == {"group_id": "example-group"}


def test_set_password_failure_retains_only_user_id(run_action, okta_request):
    okta_request.return_value = httpx2.Response(403, json={"errorSummary": "Synthetic denial"})

    result = run_action("set_password", id="example-user", new_password="synthetic-password")

    assert not result.get_status()
    assert result.get_param() == {"id": "example-user"}
    assert "synthetic-password" not in result.get_message()


def test_make_request_returns_http_status_and_body(run_action, okta_request):
    endpoint = "/api/v1/users/me"
    okta_request.return_value = httpx2.Response(
        200, json={"id": "example-user"}, request=httpx2.Request("GET", f"https://example.okta.com{endpoint}")
    )
    result = run_action("make_request", http_method="GET", endpoint=endpoint)

    assert result.get_status()
    [row] = result.get_data()
    assert row["status_code"] == 200
    assert json.loads(row["response_body"]) == {"id": "example-user"}
