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
from soar_sdk.meta.actions import ActionMeta


class ResultColumnMeta(ActionMeta):
    """Include an existing result field in the connector's native table."""

    result_column_path: str
    result_column_label: str

    def model_dump(self, *args, **kwargs):
        manifest = super().model_dump(*args, **kwargs)
        path = manifest.pop("result_column_path")
        label = manifest.pop("result_column_label")
        outputs = manifest["output"]
        last_column = max((field.get("column_order", -1) for field in outputs), default=-1)
        result_field = next(field for field in outputs if field["data_path"] == path)
        result_field.update(column_name=label, column_order=last_column + 1)
        return manifest


def result_column(field: str, label: str):
    def decorate(action):
        action.meta = ResultColumnMeta(**dict(action.meta), result_column_path=f"action_result.{field}", result_column_label=label)
        return action

    return decorate
