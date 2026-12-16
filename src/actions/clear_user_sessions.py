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
from ..client import path_id
from .results import result_column, retain_failure_parameters


class ClearUserSessionsParams(Params):
    id: str = Param(
        description="ID of user to clear sessions for", required=True, cef_types=["okta user id"], primary=True, column_name="User ID"
    )


class ClearUserSessionsOutput(ActionOutput):
    pass


class ClearUserSessionsSummary(ActionOutput):
    message: str | None = None


@result_column("message", "Message")
@app.action(
    description="Clears the specified user's sessions and revokes associated OAuth and OpenID Connect tokens",
    action_type="contain",
    read_only=False,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>USER_ADMIN</li>clear user sessions</ul>",
    render_as="table",
    summary_type=ClearUserSessionsSummary,
    output_class=ClearUserSessionsOutput,
)
@retain_failure_parameters
def clear_user_sessions(params: ClearUserSessionsParams, asset: Asset):
    with connect(asset) as client:
        row = client.get_object(f"/users/{path_id(params.id)}/sessions", method="DELETE", params={"oauthTokens": True})
    message = "Successfully cleared user sessions"
    result = ActionResult(True, message, params.model_dump())
    result.add_data(row)
    result.set_summary({"message": message})
    return result
