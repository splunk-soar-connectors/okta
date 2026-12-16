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
from soar_sdk.action_results import ActionOutput, ActionResult, OutputField, PermissiveActionOutput
from soar_sdk.params import Param, Params

from ..app import Asset, app, connect
from ..client import OktaError
from .results import result_column, retain_failure_parameters


class AddGroupParams(Params):
    name: str = Param(description="Name of the group", required=True)
    description: str = Param(description="Description of the group", required=True)


class AddGroupLinksAppsOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/groups/00gesvnn7wvqbyKSY0h7/apps"])


class AddGroupLinksLogoOutput(ActionOutput):
    href: str | None = OutputField(
        cef_types=["url"],
        example_values=["https://op1static.oktacdn.com/assets/img/logos/groups/okta-medium.d7fb831bc4e7e1a5d8bd35dfaf405d9e.png"],
    )
    name: str | None = OutputField(example_values=["medium"])
    type: str | None = OutputField(example_values=["image/png"])


class AddGroupLinksUsersOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/groups/00gesvnn7wvqbyKSY0h7/users"])


class AddGroupLinksOutput(ActionOutput):
    apps: AddGroupLinksAppsOutput | None = None
    logo: list[AddGroupLinksLogoOutput] | None = None
    users: AddGroupLinksUsersOutput | None = None


class AddGroupProfileOutput(ActionOutput):
    name: str | None = OutputField(example_values=["Test Group"], column_name="Name")
    description: str | None = OutputField(example_values=["This is my test group from an action"], column_name="Description")


class AddGroupOutput(PermissiveActionOutput):
    id: str | None = OutputField(cef_types=["okta group id"], example_values=["00gesvnn7wvqbyKSY0h7"], column_name="ID")
    profile: AddGroupProfileOutput | None = None
    type: str | None = OutputField(example_values=["OKTA_GROUP"], column_name="Type")
    links: AddGroupLinksOutput | None = OutputField(alias="_links")
    created: str | None = OutputField(example_values=["2018-04-23T17:48:55.000Z"])
    lastMembershipUpdated: str | None = OutputField(example_values=["2018-04-23T17:48:55.000Z"])
    lastUpdated: str | None = OutputField(example_values=["2018-04-23T17:48:55.000Z"])
    objectClass: list[str] | None = OutputField(example_values=["okta:user_group"])


class AddGroupSummary(ActionOutput):
    group_id: str | None = OutputField(cef_types=["okta group id"], example_values=["00gesvtfjhpW2IyC00h7"])


@result_column("message", "Message")
@app.action(
    description="Add a group",
    action_type="generic",
    read_only=False,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li></ul>",
    render_as="table",
    summary_type=AddGroupSummary,
)
@retain_failure_parameters
def add_group(params: AddGroupParams, soar: SOARClient[AddGroupSummary], asset: Asset) -> list[AddGroupOutput]:
    payload = {"profile": {"name": params.name, "description": params.description}}
    with connect(asset) as client:
        try:
            row = client.get_object("/groups", method="POST", json=payload)
        except OktaError as exc:
            if "An object with this field already exists in the current organization" not in str(exc):
                raise
            return ActionResult(True, "Group already added to organization", params.model_dump())
    soar.set_summary(AddGroupSummary(group_id=row.get("id")))
    soar.set_message("Group has been added successfully")
    return [AddGroupOutput(**row)]
