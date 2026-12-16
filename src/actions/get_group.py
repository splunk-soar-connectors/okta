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


class GetGroupParams(Params):
    group_id: str = Param(description="Group id", required=True, cef_types=["okta group id"], primary=True)


class GetGroupLinksAppsOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/groups/00gesha2ooDwDRfRI0h7/apps"])


class GetGroupLinksLogoOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"],
        example_values=["https://op1static.oktacdn.com/assets/img/logos/groups/okta-medium.d7fb831bc4e7e1a5d8bd35dfaf405d9e.png"],
    )
    name: str | None = OutputField(example_values=["medium"])
    type: str | None = OutputField(example_values=["image/png"])


class GetGroupLinksSourceOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/apps/0oambdtud0Skc25180h7"])


class GetGroupLinksUsersOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/groups/00gesha2ooDwDRfRI0h7/users"])


class GetGroupLinksOutput(ActionOutput):
    apps: GetGroupLinksAppsOutput | None = None
    logo: list[GetGroupLinksLogoOutput] | None = None
    source: GetGroupLinksSourceOutput | None = None
    users: GetGroupLinksUsersOutput | None = None


class GetGroupProfileOutput(ActionOutput):
    name: str | None = OutputField(example_values=["Everyone", "West Coast Users"], column_name="Name")
    description: str | None = OutputField(example_values=["All users in your organization", "West Coast Users"], column_name="Description")
    dn: str | None = OutputField(example_values=["CN=Allowed RODC Password Replication Group,CN=Users,DC=corp,DC=contoso,DC=com"])
    externalId: str | None = OutputField(example_values=["ytek0Im3QUKSXkLUVICyig=="])
    groupScope: str | None = OutputField(example_values=["Domain Local"])
    groupType: str | None = OutputField(example_values=["Security"])
    objectSid: str | None = OutputField(example_values=["S-1-5-21-3790544232-372029393-2474287633-571"])
    samAccountName: str | None = OutputField(example_values=["Allowed RODC Password Replication Group"])
    windowsDomainQualifiedName: str | None = OutputField(example_values=["CORP\\Allowed RODC Password Replication Group"])


class GetGroupSourceOutput(ActionOutput):
    id: str | None = OutputField(example_values=["0oambdtud0Skc25180h7"])


class GetGroupOutput(PermissiveActionOutput):
    profile: GetGroupProfileOutput | None = None
    type: str | None = OutputField(example_values=["BUILT_IN", "OKTA_GROUP"], column_name="Type")
    id: str | None = OutputField(cef_types=["okta group id"], example_values=["00gesha2ooDwDRfRI0h7"], column_name="ID")
    links: GetGroupLinksOutput | None = OutputField(alias="_links")
    created: str | None = OutputField(example_values=["2018-04-22T02:45:22.000Z"])
    lastMembershipUpdated: str | None = OutputField(example_values=["2018-04-22T02:45:22.000Z"])
    lastUpdated: str | None = OutputField(example_values=["2018-04-22T02:45:22.000Z"])
    objectClass: list[str] | None = OutputField(example_values=["okta:user_group"])
    source: GetGroupSourceOutput | None = None


@app.action(
    description="Get information about a group",
    action_type="investigate",
    read_only=True,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>APP_ADMIN</li><li>USER_ADMIN</li><li>HELP_DESK_ADMIN</li><li>GROUP_MEMBERSHIP_ADMIN</li><li>READ_ONLY_ADMIN</li><li>API_ACCESS_MANAGEMENT_ADMIN</li></ul>",
    render_as="table",
)
@retain_failure_parameters
def get_group(params: GetGroupParams, soar: SOARClient, asset: Asset) -> list[GetGroupOutput]:
    with connect(asset) as client:
        rows = object_rows(client.get_json(f"/groups/{path_id(params.group_id)}"), allow_object=True)
    soar.set_message("Successfully retrieved group")
    return [GetGroupOutput(**row) for row in rows]
