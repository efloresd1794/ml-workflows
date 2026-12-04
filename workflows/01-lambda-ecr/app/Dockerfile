FROM public.ecr.aws/lambda/python:3.12

COPY handler.py scoring.py model.json ${LAMBDA_TASK_ROOT}/

CMD ["handler.handler"]
