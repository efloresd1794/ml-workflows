# 01 — Lambda from an ECR image

A container-image Lambda scores a CSV from S3 with a linear model baked into the image. It
writes predictions to `s3://<bucket>/predictions/<date>/predictions.json`.

```
EventBridge Scheduler ──▶ Lambda (image from ECR) ──▶ S3 input/  →  S3 predictions/
```

## Payload

```json
{ "input_key": "input/latest.csv", "date": "2026-01-15" }
```

## Layout

- `app/handler.py`: validate the event, read the CSV, score it, write the result.
- `app/scoring.py`: the pure scoring logic, tested without AWS.
- `app/model.json`: the model. Replace it with your own trained model.
- `app/Dockerfile`: Lambda base image, one `COPY`.
- `scripts/deploy.sh`, `scripts/build_and_push.sh`: create the repo, push the image, update the function.

## Test

```bash
python3 -m pytest -q
```

## Notes

- The Lambda needs an image before it can be created, so the first deploy is two steps.
- A `latest` tag does not update a running Lambda by itself. `build_and_push.sh` points the
  function at the new `<git-sha>` tag.
