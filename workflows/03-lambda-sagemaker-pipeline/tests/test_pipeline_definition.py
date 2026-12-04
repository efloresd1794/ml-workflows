"""Render the Terraform template the same way Terraform does and check the pipeline graph."""

import json
import pathlib
import string

import pytest

TEMPLATE = pathlib.Path(__file__).resolve().parents[1] / "pipeline" / "definition.json.tftpl"

VALUES = {
    "bucket": "demo-bucket",
    "image_uri": "123.dkr.ecr.us-east-2.amazonaws.com/repo:latest",
    "role_arn": "arn:aws:iam::123:role/pipeline",
    "instance_type": "ml.m5.large",
    "validator_arn": "arn:aws:lambda:us-east-2:123:function:validator",
    "default_input_uri": "s3://demo-bucket/input/",
    "default_max_rmse": "1.0",
}


@pytest.fixture(scope="module")
def pipeline():
    return json.loads(string.Template(TEMPLATE.read_text()).substitute(VALUES))


def test_steps_run_in_order(pipeline):
    assert [step["Name"] for step in pipeline["Steps"]] == ["Preprocess", "Train", "Validate"]


def test_every_dependency_points_at_an_existing_step(pipeline):
    names = {step["Name"] for step in pipeline["Steps"]}
    for step in pipeline["Steps"]:
        assert set(step.get("DependsOn", [])) <= names


def test_validation_is_a_lambda_step_with_the_gate_parameter(pipeline):
    validate = pipeline["Steps"][-1]
    assert validate["Type"] == "Lambda"
    assert validate["Arguments"]["FunctionArn"] == VALUES["validator_arn"]
    assert validate["Arguments"]["InputParameters"]["max_rmse"] == {"Get": "Parameters.MaxRmse"}


def test_runs_are_isolated_by_execution_id(pipeline):
    rendered = json.dumps(pipeline)
    assert rendered.count('"Get": "Execution.PipelineExecutionId"') >= 4
