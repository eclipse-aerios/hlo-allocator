# Copyright (c) 2024 Contributors to the Eclipse Foundation
#
# See the NOTICE file(s) distributed with this work for additional
# information regarding copyright ownership.
#
# This program and the accompanying materials are made available under
# the terms of the Apache License, Version 2.0, which is available at
# https://www.apache.org/licenses/LICENSE-2.0
#
# SPDX-License-Identifier: Apache-2.0

FROM python:3.14-slim

ENV PYTHONUNBUFFERED 1

WORKDIR /src

RUN python -m venv venv
ENV PATH="/src/venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt src/ /src/

RUN pip install --upgrade pip && pip install -r requirements.txt

ENTRYPOINT ["python3", "main.py"]