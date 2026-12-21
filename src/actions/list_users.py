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


class ListUsersParams(Params):
    query: str | None = Param(description="Find a user that matches firstName, lastName, and email properties", required=False)
    filter: str | None = Param(description="Filters users with a supported expression for a subset of properties", required=False)
    search: str | None = Param(description="Searches for users with a supported filtering expression for most properties", required=False)
    limit: float | None = Param(description=RESULT_LIMIT_DESCRIPTION, required=False)


class ListUsersLinksSelfOutput(ActionOutput):
    href: str | None = OutputField(cef_types=["url"], example_values=["https://your-org.okta.com/api/v1/users/00uf6qknlgEVQhDIF0h7"])


class ListUsersLinksOutput(ActionOutput):
    self: ListUsersLinksSelfOutput | None = None


class ListUsersCredentialsEmailsOutput(ActionOutput):
    status: str | None = OutputField(example_values=["VERIFIED"])
    type: str | None = OutputField(example_values=["PRIMARY"])
    value: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"])


class ListUsersCredentialsProviderOutput(ActionOutput):
    name: str | None = OutputField(example_values=["OKTA"])
    type: str | None = OutputField(example_values=["OKTA"])


class ListUsersCredentialsRecoveryQuestionOutput(ActionOutput):
    question: str | None = OutputField(example_values=["What is the food you least liked as a child?"])


class ListUsersCredentialsOutput(ActionOutput):
    emails: list[ListUsersCredentialsEmailsOutput] | None = None
    provider: ListUsersCredentialsProviderOutput | None = None
    recovery_question: ListUsersCredentialsRecoveryQuestionOutput | None = None


class ListUsersProfileOutput(ActionOutput):
    firstName: str | None = OutputField(example_values=["First"], column_name="First Name")
    lastName: str | None = OutputField(example_values=["Last Name"], column_name="Last Name")
    city: str | None = OutputField(example_values=["Palo Alto"])
    department: str | None = OutputField(example_values=["Human Resources"])
    displayName: str | None = OutputField(example_values=["First Last"])
    email: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"])
    login: str | None = OutputField(cef_types=["user name"], example_values=["test@test.com"])
    middleName: str | None = OutputField(example_values=["Middle"])
    mobilePhone: str | None = None
    nickName: str | None = None
    primaryPhone: str | None = None
    secondEmail: str | None = OutputField(cef_types=["email"], example_values=["test@splunk.com"])
    streetAddress: str | None = OutputField(example_values=["123 Anystreet"])
    title: str | None = OutputField(example_values=["Software Engineer"])


class ListUsersTypeOutput(ActionOutput):
    id: str | None = OutputField(example_values=["otyaa8hod6wG1QvhR0h7"])


class ListUsersOutput(PermissiveActionOutput):
    status: str | None = OutputField(example_values=["ACTIVE", "PROVISIONED"], column_name="Status")
    profile: ListUsersProfileOutput | None = None
    id: str | None = OutputField(cef_types=["okta user id"], example_values=["00uf6qknlgEVQhDIF0h7"], column_name="User ID")
    lastLogin: str | None = OutputField(example_values=["2018-10-09T00:20:11.000Z"], column_name="Last Login")
    links: ListUsersLinksOutput | None = OutputField(alias="_links")
    activated: str | None = OutputField(example_values=["2018-05-25T21:01:55.000Z"])
    created: str | None = OutputField(example_values=["2018-05-25T21:01:54.000Z"])
    credentials: ListUsersCredentialsOutput | None = None
    lastUpdated: str | None = OutputField(example_values=["2018-05-25T21:01:55.000Z"])
    passwordChanged: str | None = OutputField(example_values=["2018-10-09T00:20:11.000Z"])
    statusChanged: str | None = OutputField(example_values=["2018-05-25T21:01:55.000Z"])
    type: ListUsersTypeOutput | None = None


class ListUsersSummary(ActionOutput):
    num_users: float | None = OutputField(example_values=[2, 4])


@app.action(
    description="Get the list of users",
    action_type="investigate",
    read_only=True,
    verbose='Limit parameter is used to provide total number of users to be fetched. Please provide a valid positive integer value for limit. Use the <strong>query</strong> parameter for a simple lookup of users by name, for example when creating a people picker. The value of <strong>query</strong> is matched against <strong>firstName</strong>, <strong>lastName</strong>, or <strong>email</strong>. <br />Use the <strong>filter</strong> parameter to filter on the following properties:<ul><li>status</li><li>lastUpdated</li><li>id</li><li>profile.login</li><li>profile.email</li><li>profile.firstName</li><li>profile.lastName</li></ul><p>Use the <strong>search</strong> parameter to do a case-insensitive search on the following properties:</p><ul><li>id</li><li>status</li><li>created</li><li>activated</li><li>statusChanged</li><li>lastUpdated</li></ul><p>Filter and search operators:</p><ul><li>eq: equal</li><li>sw: starts with</li><li>pr: present (has value)</li><li>gt: greater than</li><li>ge: greater than or equal</li><li>lt: less than</li><li>le: less than or equal</li></ul><p>Filter and search examples:</p><ul><li>status eq "STAGED"</li><li>lastUpdated lt "yyyy-MM-dd\'T\'HH:mm:ss.SSSZ"</li><li>lastUpdated gt "yyyy-MM-dd\'T\'HH:mm:ss.SSSZ"</li></ul><br>One of the following roles is required to run this action:<ul><li>SUPER_ADMIN</li><li>ORG_ADMIN</li><li>APP_ADMIN</li><li>USER_ADMIN</li><li>HELP_DESK_ADMIN</li><li>GROUP_MEMBERSHIP_ADMIN</li><li>READ_ONLY_ADMIN</li><li>API_ACCESS_MANAGEMENT_ADMIN</li><li>REPORT_ADMIN</li><li>MOBILE_ADMIN</li></ul>',
    render_as="table",
    summary_type=ListUsersSummary,
)
@retain_failure_parameters
def list_users(params: ListUsersParams, soar: SOARClient[ListUsersSummary], asset: Asset) -> list[ListUsersOutput]:
    limit = result_limit(params.limit)
    with connect(asset) as client:
        rows = client.paginate("/users", limit, q=params.query, filter=params.filter, search=params.search, limit_per_page=200)
    soar.set_summary(ListUsersSummary(num_users=len(rows)))
    soar.set_message(f"Num users: {len(rows)}")
    return [ListUsersOutput(**row) for row in rows]
