#!/bin/bash
set -e

helm upgrade --install fml69ohw ./helm/fml69ohw \
--namespace fml69o \
--create-namespace