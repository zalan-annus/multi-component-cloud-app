# Multi-component Cloud application - Kubernetes Homework

## 1. Application overview
This project is a multi-component, containerized cloud application deployed on Kubernetes, packaged using Helm. The goal of the application is to demonstrate microservice communication, resource management, fault tolerance and horizontal pod autoscaling.

The application contains the following components:
- **Nginx frontend**: Acts as a reverse proxy and serves the static web page. Its configuration (`nginx.conf`) and HTML file (`index.html`) are stored in a ConfigMap. It's reachable externally on port `30088`, and it forwards API requests to the python backend.

- **Python backend**: Python-based backend listening on port `5888`. It handles incoming HTTP requests, performs CPU-intensive computations, and returns responses.

- **Load generator**: A background worker component that sends concurrent HTTP requests to the backend. It uses configurable parameters, such as request interval, compute duration and the number of concurrent requests.

- **Horizontal Pod Autoscaler**: Monitors the CPU utilization of the backend Pods, and automatically scales the number of backend replicas between 2 and 5.


## 2. Architecture

![Architecture Diagram](screenshots/architecture.png)

External users can access the Nginx frontend through the `NodePort` service on port `30088`, which forwards traffic to port `80` of the Nginx Pod. Nginx serves the static web page and proxies the API calls to the python-backend `ClusterIP` service on port `5888`. That load-balances requests across the active backend Pods. The load generator sends traffic to `http://python-backend:5888/api/compute`, generating CPU load that can be monitored by the HPA. The HPA autoscales the number of backend replicas based on the monitoring.

## 3. Docker image creation
The source files are located in the `python-app/` directory. The Dockerfile uses a lightweight Python base image (alpine-based), copies `app.py` into the container, installs the dependencies, sets `APP_MODE` to `server`, and starts the application. Both `python-backend` and `load-generator` use the same image.

**Building the image:**
```bash
cd python-app
docker build -t <name>:<version> .
```
**publishing to Docker hub:**
```bash
docker push <name>:<version>
```

## 4. Kubernetes deployment

The application resources can also be run directly using `kubectl` without installing a Helm release.

```bash
helm template fml69ohw ./helm/fml69ohw \
| kubectl apply -f - -n fml69o
```
This creates all required Kubernetes resources.

## 5. Load generator

The load generator is configured through the `load-generator-config` ConfigMap, which has the following parameters:
 - **BACKEND_URL**: Internal Kubernetes DNS address with the port of the target backend service.
 - **REQUEST_INTERVAL**: The wait time in seconds between the requests.
 - **COMPUTE_DURATION**: The maximum duration of a computation in seconds.
 - **CONCURRENT_REQUESTS**: The number of parallel HTTP requests sent during each cycle.

 Adjusting the parameters allows measuring and testing the CPU utilization under different loads.


 ## 6. Resource management

 Every container has an explicit limit for the CPU and the memory usage.

 - **Request**: The minimum amount of CPU and memory guaranteed to the container. HPA calculates CPU utilization percentages relative to the CPU request.
 - **Limit**: The maximum amount of CPU and memory for a container to use. Exceeding the CPU limit causes throttling, while exceeding the memory limit terminates the container.

 Component | CPU Request | CPU Limit | Memory Request | Memory Limit
 -- | -- | -- | -- | --
 Python backend | 100m | 500m | 128Mi | 256Mi
 Nginx frontend | 50m | 250m | 64Mi | 128Mi
 Load generator | 50m | 200m | 64Mi | 128Mi

**Which component should consume most of the CPU during the high-load
experiment?**

The `python-backend` Pod, because of the CPU-intensive calculations.


## 7. Horizontal Pod Autoscaler

Automatic horizontal scaling for python backend Pods is managed by a HorizontalPodAutoscaler, configured with the following parameters:
 - **minReplicas: 2** - Ensures that at least 2 backend Pods are always running.
  - **maxReplicas: 5** - Caps the maximum number of running Pods at 5.
  - **TargetCPUUtilizationPercentage: 50** - Triggers autoscaling when average CPU usage exceeds 50% of the request.


## 8. Fault tolerance

When an active `python-backend` or `nginx-frontend` Pod gets deleted, the controller immediately detects it and schedules a replacement Pod.

Deleting an active Pod:
```bash
kubectl delete pod <pod-name> -n fml69o
```
### Example:
![Deleting Pods](screenshots/deleting_pods.png)


### Questions:

**What is the role of a Deployment?**

A deployment manages Pods and ReplicaSets to maintain desired application state. It enables zero-downtime rolling updates and rollbacks.

**What is the role of a ReplicaSet?**

A ReplicaSet ensures that a specified number of identical Pods are always running.

**What is the role of a Service?**

A Service provides a stable IP address and a port to expose Pods. It also load-balances the incoming traffic.

**Why does deleting a Pod not permanently break the application?**

The ReplicaSet immediately creates a replacement Pod. While this is happening, the Service routes the traffic to the healthy Pods.

**What happens to the HPA replica count when a Python Pod is deleted?**

The replica count doesn't change so the ReplicaSet immediately recreates the Pod.


## 9. Helm

All Kubernetes resources are packaged into a Helm chart located at `helm/fml69ohw`. All of the configuration parameters (`images, replica count, limits etc.`) can be modified in `values.yaml`.

**Validation and installation:**
```bash
#Validate chart syntax
helm lint ./helm/fml69ohw

#make the file executable and install the chart
chmod +x deploy.sh
./deploy.sh
```

**Content of deploy.sh:**
```bash
#!/bin/bash
set -e

helm upgrade --install fml69ohw ./helm/fml69ohw \
  --namespace fml69o \
  --create-namespace
```



**Upgrade:**

After modifying a parameter in `helm/fml69ohw/values.yaml`, re-running `./deploy.sh` performs an upgrade:
```bash
#upgrade the release to the next revision level
./deploy.sh

#restart the load-generator deployment so the Pods pick up the updated values
kubectl rollout restart deployment/python-load-generator -n fml69o

#Inspect release history
helm history fml69ohw -n fml69o
```


**Uninstallation:**

```bash
helm uninstall fml69ohw -n fml69o
```

Uninstalling removes all 8 Kubernetes resources created by the chart, only the namespace remains active.



## 10. Testing

### 10.1 The Nginx frontend

After updating the Nginx ConfigMap, and applying the updated configuration:

![](screenshots/curl_v2.png)

### 10.2 Successful communication with the Python backend


```bash
curl http://10.254.0.88:30088/api/message
{"application":"Kubernetes homework","message":"Hello from Python, version 2.0!"}
```

### 10.3 Two different Python backend hostnames
```bash
curl http://10.254.0.88:30088/api/info
{"app_version":"1.0","hostname":"python-backend-c7bf76568-58m8b"}

curl http://10.254.0.88:30088/api/info
{"app_version":"1.0","hostname":"python-backend-c7bf76568-bkd7h"}
```

### 10.4 Calling /api/compute with and without parameters
```bash
curl http://10.254.0.88:30088/api/compute
{"calculation":"prime numbers","count_result":68442,"execution_time":3.01926513,"hostname":"python-backend-c7bf76568-tzmjt"}

curl http://10.254.0.88:30088/api/compute?seconds=5
{"calculation":"prime numbers","count_result":97390,"execution_time":5.01621789,"hostname":"python-backend-c7bf76568-tzmjt"}
```

### 10.5 CPU consumption during load generation

 CPU utilization with **low load**:
![Low load](screenshots/low_load-b.png)

 CPU utilization with **medium load**:
![Medium load](screenshots/medium_load-b.png)

 CPU utilization with **high load**:
![High load](screenshots/high_load-b.png)

### 10.6 HPA scaling

**Scaling-down**: number of replicas while traffic decreases over time:
![Scaling down](screenshots/scaling_down.png)

**Scaling-up**: number of replicas while traffic increases over time:
![Scaling up](screenshots/scaling_up.png)

When **scaling-up** under heavy load, the number of replicas reaches its limit (5), so average CPU usage rises further:
![Scaling up](screenshots/scaling_up_heavy.png)

### 10.7 Helm installation, upgrade and uninstallation

**Helm installation:**
![](screenshots/helm_install.png)

**Helm upgrade:**
![](screenshots/helm_upgrade.png)

**Helm uninstallation:**
![](screenshots/helm_uninstall.png)

### 10.8 Query all the resources
![](screenshots/get_all.png)