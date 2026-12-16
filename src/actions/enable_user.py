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
from .user_management import existing_status


class EnableUserParams(Params):
    id: str = Param(description="ID of user to enable", required=True, cef_types=["okta user id"], primary=True, column_name="User ID")


class EnableUserOutput(ActionOutput):
    pass


class EnableUserSummary(ActionOutput):
    user_status: str | None = None
    message: str | None = None


@result_column("message", "Message")
@app.action(
    description="Enables the specified user",
    action_type="correct",
    read_only=False,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>USER_ADMIN</li></ul>",
    render_as="table",
    summary_type=EnableUserSummary,
    output_class=EnableUserOutput,
)
@retain_failure_parameters
def enable_user(params: EnableUserParams, asset: Asset):
    user_path = f"/users/{path_id(params.id)}"
    with connect(asset) as client:
        try:
            row = client.get_object(f"{user_path}/lifecycle/unsuspend", method="POST")
        except OktaError as exc:
            if "Cannot unsuspend a user that is not suspended" not in str(exc):
                raise
            return existing_status(client, params, user_path, disable=False)

    message = "Successfully enabled the user"
    result = ActionResult(True, message, params.model_dump())
    result.add_data(row)
    result.set_summary({"message": message})
    return result
