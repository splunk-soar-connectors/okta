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
from ..client import object_rows, path_id
from .results import retain_failure_parameters


class GetUserGroupsParams(Params):
    user_id: str = Param(description="User id", required=True, cef_types=["okta user id"], primary=True)


class GetUserGroupsProfileOutput(ActionOutput):
    name: str | None = OutputField(example_values=["Everyone"], column_name="Name")
    description: str | None = OutputField(example_values=["All users in your organization"], column_name="Description")


class GetUserGroupsLinksAppsOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://test.okta.com/api/v1/groups/00erfdscocsNAbvEyn0h7/apps"])


class GetUserGroupsLinksLogoOutput(ActionOutput):
    href: str | None = OutputField(
        example_values=["https://op1static.oktacdn.com/assets/img/logos/groups/odyssey/okta-medium.1a5ebrgdfdvb796c235d86b47e3bb.png"]
    )
    name: str | None = OutputField(example_values=["medium"])
    type: str | None = OutputField(example_values=["image/png"])


class GetUserGroupsLinksUsersOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://test.okta.com/api/v1/groups/00gaa8hergfbvEyn0h7/users"])


class GetUserGroupsLinksOutput(ActionOutput):
    apps: GetUserGroupsLinksAppsOutput | None = None
    logo: list[GetUserGroupsLinksLogoOutput] | None = None
    users: GetUserGroupsLinksUsersOutput | None = None


class GetUserGroupsOutput(PermissiveActionOutput):
    id: str | None = OutputField(cef_types=["okta group id"], example_values=["00gaa8rtgdsvAbvEyn0h7"], column_name="Group ID")
    profile: GetUserGroupsProfileOutput | None = None
    type: str | None = OutputField(example_values=["BUILT_IN"], column_name="Type")
    links: GetUserGroupsLinksOutput | None = OutputField(alias="_links")
    created: str | None = OutputField(example_values=["2017-04-26T01:37:27.000Z"])
    lastMembershipUpdated: str | None = OutputField(example_values=["2022-04-18T13:26:01.000Z"])
    lastUpdated: str | None = OutputField(example_values=["2017-04-26T01:37:27.000Z"])


class GetUserGroupsSummary(ActionOutput):
    total_groups: float | None = None


@app.action(
    description="List groups the user is part of",
    action_type="investigate",
    read_only=True,
    render_as="table",
    summary_type=GetUserGroupsSummary,
)
@retain_failure_parameters
def get_user_groups(params: GetUserGroupsParams, soar: SOARClient[GetUserGroupsSummary], asset: Asset) -> list[GetUserGroupsOutput]:
    with connect(asset) as client:
        rows = object_rows(client.get_json(f"/users/{path_id(params.user_id)}/groups"))
    soar.set_summary(GetUserGroupsSummary(total_groups=len(rows)))
    soar.set_message(f"Total groups: {len(rows)}")
    return [GetUserGroupsOutput(**row) for row in rows]
