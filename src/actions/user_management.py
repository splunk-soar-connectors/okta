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
from soar_sdk.action_results import ActionResult
from soar_sdk.params import Params

from ..client import OktaClient, OktaError, path_id


def existing_status(client: OktaClient, params: Params, user_path: str, *, disable: bool) -> ActionResult:
    operation = "suspended" if disable else "unsuspended"
    try:
        status = client.get_object(user_path).get("status")
    except OktaError:
        status = None

    expected = ("SUSPENDED", "DEPROVISIONED") if disable else ("ACTIVE",)
    succeeded = status in expected
    if succeeded:
        state = "disabled" if disable else "enabled"
        message = f"User is already {state}"
    elif status:
        suffix = " The user is not disabled." if disable else ""
        message = f"User could not be {operation}: current lifecycle status is {status}.{suffix}"
    else:
        message = f"User could not be {operation} and the current lifecycle status could not be verified."

    result = ActionResult(succeeded, message, params.model_dump())
    summary = {"message": message}
    if status:
        summary["user_status"] = status
    result.set_summary(summary)
    return result


def profile_value(client: OktaClient, endpoint: str, field: str, error_message: str) -> str:
    try:
        profile = client.get_object(endpoint).get("profile")
    except OktaError as exc:
        raise OktaError(error_message) from exc
    value = profile.get(field) if isinstance(profile, dict) else None
    if not isinstance(value, str):
        raise OktaError(f"{error_message}. Okta did not provide a profile {field}.")
    return value


def update_membership(client: OktaClient, group_id: str, user_id: str, method: str) -> tuple[dict, dict]:
    user_path = f"/users/{path_id(user_id)}"
    group_path = f"/groups/{path_id(group_id)}"
    user_name = profile_value(client, user_path, "login", f"Invalid user_id: {user_id}")
    group_name = profile_value(client, group_path, "name", f"Invalid group_id: {group_id}")
    membership = {"user_id": user_id, "user_name": user_name, "group_id": group_id, "group_name": group_name}
    row = client.get_object(f"{group_path}{user_path}", method=method)
    return row or membership, membership
