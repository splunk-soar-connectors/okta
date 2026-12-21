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
from ..client import RESULT_LIMIT_DESCRIPTION, result_limit
from .results import retain_failure_parameters


class ListUserGroupsParams(Params):
    query: str | None = Param(description="Find a group that matches name property", required=False)
    filter: str | None = Param(description="Filters groups with a supported expression for a subset of properties", required=False)
    limit: float | None = Param(description=RESULT_LIMIT_DESCRIPTION, required=False)


class ListUserGroupsLinksAppsOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/groups/00gaa8hocsNAbvEyn0h7/apps"])


class ListUserGroupsLinksLogoOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"],
        example_values=["https://op1static.oktacdn.com/assets/img/logos/groups/okta-medium.d7fb831bc4e7e1a5d8bd35dfaf405d9e.png"],
    )
    name: str | None = OutputField(example_values=["medium"])
    type: str | None = OutputField(example_values=["image/png"])


class ListUserGroupsLinksSourceOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/apps/0oambdtud0Skc25180h7"])


class ListUserGroupsLinksUsersOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/groups/00gaa8hocsNAbvEyn0h7/users"])


class ListUserGroupsLinksOutput(ActionOutput):
    apps: ListUserGroupsLinksAppsOutput | None = None
    logo: list[ListUserGroupsLinksLogoOutput] | None = None
    source: ListUserGroupsLinksSourceOutput | None = None
    users: ListUserGroupsLinksUsersOutput | None = None


class ListUserGroupsProfileOutput(ActionOutput):
    name: str | None = OutputField(example_values=["Everyone"], column_name="Name")
    description: str | None = OutputField(example_values=["All users in your organization"], column_name="Description")
    dn: str | None = OutputField(example_values=["CN=test,CN=Users,DC=corp,DC=contoso,DC=com"])
    externalId: str | None = OutputField(example_values=["LJyUsvmUbEym1qdAPg8usg=="])
    groupScope: str | None = OutputField(example_values=["Universal"])
    groupType: str | None = OutputField(example_values=["Distribution"])
    objectSid: str | None = OutputField(example_values=["S-1-5-21-3790544232-372029393-2474287633-1631"])
    samAccountName: str | None = OutputField(example_values=["test"])
    windowsDomainQualifiedName: str | None = OutputField(example_values=["CORP\\test"])


class ListUserGroupsSourceOutput(ActionOutput):
    id: str | None = OutputField(example_values=["0oambdtud0Skc25180h7"])


class ListUserGroupsOutput(PermissiveActionOutput):
    id: str | None = OutputField(cef_types=["okta group id"], example_values=["00gaa8hocsNAbvEyn0h7"], column_name="ID")
    profile: ListUserGroupsProfileOutput | None = None
    type: str | None = OutputField(example_values=["BUILT_IN"], column_name="Type")
    links: ListUserGroupsLinksOutput | None = OutputField(alias="_links")
    created: str | None = OutputField(example_values=["2017-04-26T01:37:27.000Z"])
    lastMembershipUpdated: str | None = OutputField(example_values=["2017-09-07T21:27:50.000Z"])
    lastUpdated: str | None = OutputField(example_values=["2017-04-26T01:37:27.000Z"])
    objectClass: list[str] | None = OutputField(example_values=["okta:user_group"])
    source: ListUserGroupsSourceOutput | None = None


class ListUserGroupsSummary(ActionOutput):
    num_groups: float | None = OutputField(example_values=[4])


@app.action(
    description="Enumerates Groups in your organization with pagination. A subset of Groups can be returned that match a supported filter expression or query",
    action_type="investigate",
    read_only=True,
    verbose="Limit parameter is used to provide total number of user groups to be fetched. Please provide a valid positive integer value for limit. Use the <strong>query</strong> parameter for a simple lookup of groups by name, for example when creating a people picker. The value of <strong>query</strong> is matched against <strong>name</strong>. <br />Use the <strong>filter</strong> parameter to filter on the following properties:<ul><li>type</li><li>lastMembershipUpdated</li><li>id</li><li>lastUpdated</li></ul><br>One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>APP_ADMIN</li><li>USER_ADMIN</li><li>HELP_DESK_ADMIN</li><li>GROUP_MEMBERSHIP_ADMIN</li><li>READ_ONLY_ADMIN</li><li>API_ACCESS_MANAGEMENT_ADMIN</li><li>MOBILE_ADMIN</li></ul>",
    render_as="table",
    summary_type=ListUserGroupsSummary,
)
@retain_failure_parameters
def list_user_groups(params: ListUserGroupsParams, soar: SOARClient[ListUserGroupsSummary], asset: Asset) -> list[ListUserGroupsOutput]:
    limit = result_limit(params.limit)
    with connect(asset) as client:
        rows = client.paginate("/groups", limit, q=params.query, filter=params.filter, limit_per_page=200)
    soar.set_summary(ListUserGroupsSummary(num_groups=len(rows)))
    soar.set_message(f"Num groups: {len(rows)}")
    return [ListUserGroupsOutput(**row) for row in rows]
