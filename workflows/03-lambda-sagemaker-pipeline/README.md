# 03 — Lambda launches a SageMaker Pipeline

A SageMaker Pipeline runs three steps. Step 1 cleans the data, step 2 trains, step 3 is a
validation Lambda that is the quality gate. A model above the RMSE threshold fails the run,
and the failure alert fires.

```
Lambda launcher ─▶ SageMaker Pipeline
                     Preprocess (Processing) → Train (Processing) → Validate (Lambda step)
                                                                       │ raises if rmse > max
                                                                       ▼
                                  EventBridge (Failed) ─▶ SNS alerts
```

Each execution writes to its own prefix: `s3://<bucket>/runs/<execution-id>/{clean,train}/`.

## Payload

```json
{ "input_uri": "s3://<bucket>/input/", "max_rmse": "1.0", "date": "2026-01-15" }
```

## Layout

- `pipeline/definition.json.tftpl`: the pipeline graph. Terraform fills in the values
  (`aws_sagemaker_pipeline` takes the rendered JSON).
- `app/launcher/handler.py`: starts one execution.
- `app/validator/handler.py`: the quality gate.
- `app/processing/`: `preprocess.py`, `train.py`, one image for both steps.

## Test

```bash
python3 -m pytest -q
```

`test_pipeline_definition.py` renders the template and checks the step order, the
dependencies and the gate's parameter.

## Notes

- The pipeline role may invoke only the validator, and the validator reads only `runs/*`.
- To run the pipeline from the console, use the default parameter values or pass an execution
  payload to the launcher.
