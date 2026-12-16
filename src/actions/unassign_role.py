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

from soar_sdk.action_results import ActionOutput, ActionResult
from soar_sdk.params import Param, Params

from ..app import Asset, app, connect
from ..client import OktaError, path_id
from .results import result_column, retain_failure_parameters


class UnassignRoleParams(Params):
    user_id: str = Param(description="User ID", required=True, cef_types=["okta user id"], primary=True, column_name="User ID")
    role_id: str = Param(description="ID of rule", required=True, cef_types=["okta role id"], primary=True, column_name="Role ID")


class UnassignRoleOutput(ActionOutput):
    pass


class UnassignRoleSummary(ActionOutput):
    message: str | None = None


@result_column("message", "Message")
@app.action(
    description="Unassign a role to a user",
    action_type="generic",
    read_only=False,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li></ul>",
    render_as="table",
    summary_type=UnassignRoleSummary,
    output_class=UnassignRoleOutput,
)
@retain_failure_parameters
def unassign_role(params: UnassignRoleParams, asset: Asset):
    user_path = f"/users/{path_id(params.user_id)}"
    with connect(asset) as client:
        try:
            client.get_object(user_path)
        except OktaError as exc:
            raise OktaError("Please provide a valid user_id") from exc
        try:
            client.get_json(f"{user_path}/roles/{path_id(params.role_id)}", method="DELETE")
        except OktaError as exc:
            if "Not found" not in str(exc):
                raise
            message = "Role is not assigned to user"
            result = ActionResult(False, message, params.model_dump())
            result.add_data({})
            result.set_summary({"message": message})
            return result
    message = "Successfully unassigned role to user"
    result = ActionResult(True, message, params.model_dump())
    result.set_summary({"message": message})
    return result
