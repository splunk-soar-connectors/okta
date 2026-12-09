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

from soar_sdk.abstract import SOARClient
from soar_sdk.action_results import OutputField, PermissiveActionOutput
from soar_sdk.params import Param, Params

from ..app import Asset, app, connect
from ..client import path_id, validate_choice
from .results import retain_failure_parameters


RECEIVE_TYPES = ("Email", "UI")


class ResetPasswordParams(Params):
    user_id: str = Param(description="User id", required=True, cef_types=["okta user id"], primary=True, column_name="User ID")
    receive_type: str = Param(
        description="Return one-time token via email or in UI",
        required=True,
        default="Email",
        value_list=list(RECEIVE_TYPES),
        column_name="Receive Type",
    )


class ResetPasswordOutput(PermissiveActionOutput):
    resetPasswordUrl: str | None = OutputField(
        cef_types=["url"], example_values=["https://your-org.okta.com/reset_password/s-HbbqSmqoCLn0pdYTzx"], column_name="Reset URL"
    )


@app.action(
    description="Generate a one-time token that can be used to reset the user's password",
    action_type="correct",
    read_only=False,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>USER_ADMIN</li><li>HELP_DESK_ADMIN</li></ul>",
    render_as="table",
)
@retain_failure_parameters
def reset_password(params: ResetPasswordParams, soar: SOARClient, asset: Asset) -> ResetPasswordOutput:
    validate_choice(params.receive_type, RECEIVE_TYPES, "receive_type")
    with connect(asset) as client:
        row = client.get_object(
            f"/users/{path_id(params.user_id)}/lifecycle/reset_password", method="POST", params={"sendEmail": params.receive_type == "Email"}
        )
    soar.set_message("Successfully created one-time token for user to reset password")
    return ResetPasswordOutput(**row)
