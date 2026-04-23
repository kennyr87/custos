#!/usr/bin/env bash

# export all environment variables
set -a
if [ -f "./.env" ]; then
  source ./.env
fi
set +a
