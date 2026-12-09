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
from .results import retain_failure_parameters
from .user_management import update_membership


class RemoveGroupUserParams(Params):
    group_id: str = Param(description="Group id", required=True, cef_types=["okta group id"], primary=True)
    user_id: str = Param(description="User id", required=True, cef_types=["okta user id"], primary=True)


class RemoveGroupUserOutput(PermissiveActionOutput):
    user_name: str | None = OutputField(cef_types=["user name", "email"], column_name="User Name")
    group_name: str | None = OutputField(column_name="Group Name")
    user_id: str | None = OutputField(cef_types=["okta user id"], column_name="User ID")
    group_id: str | None = OutputField(cef_types=["okta group id"], column_name="Group ID")
    status: str | None = OutputField(example_values=["success", "failed"], column_name="Status")


class RemoveGroupUserSummary(ActionOutput):
    group_id: str | None = OutputField(example_values=["00gw7z0fzcJdhfDSb0h7"])
    group_name: str | None = OutputField(example_values=["test_group"])
    user_id: str | None = OutputField(example_values=["00u149z08g1Ln68zy0h8"])
    user_name: str | None = OutputField(example_values=["john.doe@email.com"])


@app.action(
    description="Remove a user from a group",
    action_type="generic",
    read_only=False,
    verbose="Removes a user from a group of OKTA_GROUP type. You can modify only memberships for groups of OKTA_GROUP type. Application imports are responsible for managing group memberships for groups of APP_GROUP type such as Active Directory groups.",
    render_as="table",
    summary_type=RemoveGroupUserSummary,
)
@retain_failure_parameters
def remove_group_user(params: RemoveGroupUserParams, soar: SOARClient[RemoveGroupUserSummary], asset: Asset) -> RemoveGroupUserOutput:
    with connect(asset) as client:
        row, membership = update_membership(client, params.group_id, params.user_id, "DELETE")
    soar.set_summary(RemoveGroupUserSummary(**membership))
    soar.set_message(f"Removed user '{membership['user_name']}' ({params.user_id}) from group '{membership['group_name']}' ({params.group_id})")
    return RemoveGroupUserOutput(**(row | {"status": "success"}))
