# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
from soar_sdk.action_results import PermissiveActionOutput

from .app import app


def view_rows(outputs: list[PermissiveActionOutput]) -> dict:
    return {"results": [{"data": [item.model_dump() for item in outputs]}]}


@app.view_handler(template="display_add_group.html")
def display_add_group(outputs: list[PermissiveActionOutput]) -> dict:
    return view_rows(outputs)


@app.view_handler(template="display_get_group.html")
def display_get_group(outputs: list[PermissiveActionOutput]) -> dict:
    return view_rows(outputs)


@app.view_handler(template="display_get_user.html")
def display_get_user(outputs: list[PermissiveActionOutput]) -> dict:
    return view_rows(outputs)


@app.view_handler(template="display_identity_providers.html")
def display_identity_providers(outputs: list[PermissiveActionOutput]) -> dict:
    return view_rows(outputs)


@app.view_handler(template="display_list_user.html")
def display_list_user(outputs: list[PermissiveActionOutput]) -> dict:
    return view_rows(outputs)


@app.view_handler(template="display_list_user_groups.html")
def display_list_user_groups(outputs: list[PermissiveActionOutput]) -> dict:
    return view_rows(outputs)


@app.view_handler(template="display_set_password.html")
def display_set_password(outputs: list[PermissiveActionOutput]) -> dict:
    return view_rows(outputs)
