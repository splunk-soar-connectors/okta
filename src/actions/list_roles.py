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
from ..client import path_id
from .results import retain_failure_parameters


class ListRolesParams(Params):
    user_id: str = Param(description="User ID", required=True, cef_types=["okta user id"], primary=True)


class ListRolesLinksAssigneeOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/users/00uvgl84d0wO31Lr60h7"])


class ListRolesLinksSelfOutput(ActionOutput):
    href: str | None = OutputField(example_values=["https://your-org.okta.com/api/v1/users/00uqeqeo07E1ALkVG0h7"])


class ListRolesLinksOutput(ActionOutput):
    assignee: ListRolesLinksAssigneeOutput | None = None
    self: ListRolesLinksSelfOutput | None = None


class ListRolesCredentialsEmailsOutput(ActionOutput):
    status: str | None = OutputField(example_values=["VERIFIED"])
    type: str | None = OutputField(example_values=["PRIMARY"])
    value: str | None = OutputField(example_values=["test@example.com"])


class ListRolesCredentialsProviderOutput(ActionOutput):
    name: str | None = OutputField(example_values=["OKTA"])
    type: str | None = OutputField(example_values=["OKTA"])


class ListRolesCredentialsRecoveryQuestionOutput(ActionOutput):
    question: str | None = OutputField(example_values=["What is the food you least liked as a child?"])


class ListRolesCredentialsOutput(ActionOutput):
    emails: list[ListRolesCredentialsEmailsOutput] | None = None
    provider: ListRolesCredentialsProviderOutput | None = None
    recovery_question: ListRolesCredentialsRecoveryQuestionOutput | None = None


class ListRolesProfileOutput(ActionOutput):
    city: str | None = OutputField(example_values=["Palo Alto"])
    department: str | None = OutputField(example_values=["cédille"])
    displayName: str | None = OutputField(example_values=["cédille"])
    email: str | None = OutputField(example_values=["test@example.com"])
    firstName: str | None = OutputField(example_values=["Herman2"])
    lastName: str | None = OutputField(example_values=["Edwards"])
    login: str | None = OutputField(cef_types=["user name"], example_values=["test@example.com"])
    middleName: str | None = OutputField(example_values=["cédille"])
    mobilePhone: str | None = None
    nickName: str | None = OutputField(example_values=["cédille"])
    primaryPhone: str | None = None
    secondEmail: str | None = None
    streetAddress: str | None = OutputField(example_values=["123 Anystreet"])
    title: str | None = OutputField(example_values=["Leader of Herman's Hermits"])


class ListRolesOutput(PermissiveActionOutput):
    status: str | None = OutputField(example_values=["ACTIVE"], column_name="Status")
    label: str | None = OutputField(example_values=["Application Administrator"], column_name="Label")
    type: str | None = OutputField(example_values=["APP_ADMIN"], column_name="Type")
    id: str | None = OutputField(cef_types=["okta role id"], example_values=["IFIFAX2BIRGUSTQ"], column_name="Role ID")
    links: ListRolesLinksOutput | None = OutputField(alias="_links")
    activated: str | None = None
    assignmentType: str | None = OutputField(example_values=["USER"])
    created: str | None = OutputField(example_values=["2018-04-21T02:42:31.000Z"])
    credentials: ListRolesCredentialsOutput | None = None
    lastLogin: str | None = None
    lastUpdated: str | None = OutputField(example_values=["2018-04-21T02:42:31.000Z"])
    passwordChanged: str | None = None
    profile: ListRolesProfileOutput | None = None
    statusChanged: str | None = None


class ListRolesSummary(ActionOutput):
    num_roles: float | None = OutputField(example_values=[2])


@app.action(
    description="Lists all roles assigned to a user",
    action_type="investigate",
    read_only=True,
    verbose="One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li></ul>",
    render_as="table",
    summary_type=ListRolesSummary,
)
@retain_failure_parameters
def list_roles(params: ListRolesParams, soar: SOARClient[ListRolesSummary], asset: Asset) -> list[ListRolesOutput]:
    with connect(asset) as client:
        rows = client.paginate(f"/users/{path_id(params.user_id)}/roles")
    soar.set_summary(ListRolesSummary(num_roles=len(rows)))
    soar.set_message(f"Num roles: {len(rows)}")
    return [ListRolesOutput(**row) for row in rows]
