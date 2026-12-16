# fml69ohw Helm Chart

This Helm Chart deploys the Kubernetes homework application into a namespace.

## Deployed Resources:

The Chart creates the following Kubernetes resources:
 - **Deployments**: nginx-frontend, python-backend, python-load-generator
 - **Services**: nginx-frontend, python-backend
 - **ConfigMaps**: nginx-config, load-generator-config
 - **HPA**: python-hpa