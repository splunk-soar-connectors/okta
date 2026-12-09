# Copyright (c) 2018-2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software distributed under
# the License is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND,
# either express or implied. See the License for the specific language governing permissions
# and limitations under the License.

from soar_sdk.action_results import ActionOutput, ActionResult, OutputField
from soar_sdk.params import Param, Params

from ..app import Asset, app, connect
from ..client import OktaError, path_id
from .results import retain_failure_parameters
from .user_management import existing_status


class DisableUserParams(Params):
    id: str = Param(description="ID of user to disable", required=True, cef_types=["okta user id"], primary=True, column_name="User ID")


class DisableUserOutput(ActionOutput):
    pass


class DisableUserSummary(ActionOutput):
    user_status: str | None = None
    message: str | None = OutputField(column_name="Message")


@app.action(
    description="Disables the specified user",
    action_type="contain",
    read_only=False,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>USER_ADMIN</li></ul>",
    render_as="table",
    summary_type=DisableUserSummary,
    output_class=DisableUserOutput,
)
@retain_failure_parameters
def disable_user(params: DisableUserParams, asset: Asset):
    user_path = f"/users/{path_id(params.id)}"
    result = None
    row = None
    with connect(asset) as client:
        try:
            row = client.get_object(f"{user_path}/lifecycle/suspend", method="POST")
        except OktaError as exc:
            if "Cannot suspend a user that is not active" not in str(exc):
                raise
            result = existing_status(client, params, user_path, disable=True)
            if not result.get_status() or result.get_summary().get("user_status") == "DEPROVISIONED":
                return result

        try:
            client.get_json(f"{user_path}/sessions", method="DELETE", params={"oauthTokens": True})
        except OktaError as exc:
            raise OktaError("User was suspended, but existing sessions or OAuth tokens could not be revoked") from exc

    if result is not None:
        return result

    message = "Successfully disabled the user"
    result = ActionResult(True, message, params.model_dump())
    if row is not None:
        result.add_data(row)
    result.set_summary({"message": message})
    return result
