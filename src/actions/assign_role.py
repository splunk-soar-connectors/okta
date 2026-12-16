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
from soar_sdk.action_results import ActionOutput, OutputField, PermissiveActionOutput
from soar_sdk.params import Param, Params

from ..app import Asset, app, connect
from ..client import OktaError, path_id, validate_choice
from .results import retain_failure_parameters


ROLE_TYPES = (
    "SUPER_ADMIN",
    "ORG_ADMIN",
    "API_ACCESS_MANAGEMENT_ADMIN",
    "APP_ADMIN",
    "USER_ADMIN",
    "MOBILE_ADMIN",
    "HELP_DESK_ADMIN",
    "GROUP_MEMBERSHIP_ADMIN",
    "REPORT_ADMIN",
    "READ_ONLY_ADMIN",
)


class AssignRoleParams(Params):
    user_id: str = Param(description="User ID", required=True, cef_types=["okta user id"], primary=True)
    type: str = Param(
        description="Type of role",
        required=True,
        value_list=list(ROLE_TYPES),
    )


class AssignRoleLinksAssigneeOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/users/00uvgl84d0wO31Lr60h7"])


class AssignRoleLinksOutput(ActionOutput):
    assignee: AssignRoleLinksAssigneeOutput | None = None


class AssignRoleOutput(PermissiveActionOutput):
    label: str | None = OutputField(example_values=["Mobile Administrator"], column_name="Label")
    type: str | None = OutputField(example_values=["MOBILE_ADMIN"], column_name="Type")
    id: str | None = OutputField(cef_types=["okta role id"], example_values=["ra1esbjllgTr0yoz60h7"], column_name="Role ID")
    links: AssignRoleLinksOutput | None = OutputField(alias="_links")
    assignmentType: str | None = OutputField(example_values=["USER"])
    created: str | None = OutputField(example_values=["2018-04-21T06:56:01.000Z"])
    lastUpdated: str | None = OutputField(example_values=["2018-04-21T06:56:01.000Z"])
    status: str | None = OutputField(example_values=["ACTIVE"])


@app.action(
    description="Assign a role to a user",
    action_type="generic",
    read_only=False,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li></ul>",
    render_as="table",
)
@retain_failure_parameters
def assign_role(params: AssignRoleParams, soar: SOARClient, asset: Asset) -> list[AssignRoleOutput]:
    validate_choice(params.type, ROLE_TYPES, "type")
    with connect(asset) as client:
        try:
            row = client.get_object(f"/users/{path_id(params.user_id)}/roles", method="POST", json={"type": params.type})
        except OktaError as exc:
            if "The role specified is already assigned to the user" not in str(exc):
                raise
            soar.set_message("Role is already assigned to user")
            return []
    soar.set_message("Successfully assigned role to user")
    return [AssignRoleOutput(**row)]
