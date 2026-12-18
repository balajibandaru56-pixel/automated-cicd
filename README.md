# Automated CI/CD Pipeline with Docker, Jenkins & Kubernetes

## Project outcome
A GitHub push triggers Jenkins. Jenkins checks out code, runs pytest, builds a Docker image tagged with the Git commit SHA, scans it with Trivy, pushes it to Docker Hub, uses Terraform to create a Kubernetes namespace, and deploys the image. Kubernetes runs two replicas with health probes and optional CPU autoscaling. Prometheus scrapes application metrics and Grafana visualizes them.

## Tools
Git, GitHub, Jenkins, Python/Flask, pytest, Docker, Trivy, Docker Hub, Kubernetes/Minikube, Terraform, Prometheus and Grafana.

## Prerequisites
Install Git, Docker Desktop, Python 3.12+, kubectl, Minikube, Terraform 1.5+, Jenkins and Trivy. On Windows, use Docker Desktop with WSL2 integration and run the Jenkins agent plus CLI tools in Ubuntu/WSL2. Jenkins must use the same Docker daemon and kubeconfig/context as the CLI.

Start local Kubernetes:
```bash
minikube start --driver=docker
minikube addons enable metrics-server
kubectl get nodes
```

## Step 1 — test and run locally
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -v
docker compose up --build
```
Visit `http://localhost:5000/`, `/health`, and `/metrics`. Stop Compose with Ctrl+C and `docker compose down`.

## Step 2 — push to GitHub
Create a GitHub repository, then:
```bash
git init
git add .
git commit -m "Initial CI/CD project"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```
Edit `DOCKER_IMAGE` in `Jenkinsfile` and the sample image in `k8s/deployment.yaml` to use your Docker Hub username.

## Step 3 — configure Jenkins
Create a Jenkins Pipeline job using **Pipeline script from SCM**, Git, your repository URL, branch `main`, and Script Path `Jenkinsfile`. Install Git, Pipeline, Credentials Binding and Workspace Cleanup plugins. Add a Jenkins credential of type Username with password: ID `dockerhub-creds`, username your Docker Hub username, password a Docker Hub access token (not your account password).

The Jenkins Linux agent needs `python3`, `pip`, `docker`, `trivy`, `terraform`, `kubectl`, Git, Docker daemon access and a valid kubeconfig for Minikube. The Jenkinsfile uses Linux `sh` steps. Do not give an untrusted shared agent privileged Docker socket access.

## Step 4 — run the pipeline
Click **Build Now**. Pipeline stages:
1. Checkout source from GitHub.
2. Install dependencies and run pytest.
3. Build Docker image tagged with short Git SHA.
4. Scan image for HIGH/CRITICAL vulnerabilities with Trivy.
5. Authenticate and push image to Docker Hub.
6. Terraform creates the `cicd-demo` namespace.
7. kubectl applies manifests, updates the image and waits for rollout.

Terraform can also be run manually from `terraform/`:
```bash
terraform init
terraform plan -var="namespace=cicd-demo"
terraform apply -var="namespace=cicd-demo"
```

## Step 5 — automatic GitHub trigger
In Jenkins job configuration, enable **GitHub hook trigger for GITScm polling**. Add a GitHub webhook at `https://YOUR-JENKINS-HOST/github-webhook/`, content type `application/json`, push events. GitHub cannot reach localhost; use a secured reachable endpoint or configure SCM polling. Never expose unauthenticated Jenkins publicly.

## Step 6 — validate deployment
```bash
kubectl get pods,deployments,services,hpa -n cicd-demo
kubectl rollout status deployment/cicd-demo -n cicd-demo
minikube service cicd-demo -n cicd-demo --url
kubectl logs deployment/cicd-demo -n cicd-demo
```
Change the response message in `app/app.py`, commit and push. Confirm a new Jenkins run, new image tag, successful rollout and changed app response.

## Step 7 — monitoring
```bash
kubectl apply -n cicd-demo -f monitoring/prometheus-config.yaml
kubectl apply -n cicd-demo -f monitoring/prometheus.yaml
kubectl apply -n cicd-demo -f monitoring/grafana.yaml
minikube service prometheus -n cicd-demo --url
minikube service grafana -n cicd-demo --url
```
Grafana demo login: `admin` / `change-this-password`. Change it immediately. Add Prometheus data source URL `http://prometheus:9090`. Example PromQL:
```promql
sum(rate(demo_http_requests_total[5m]))
```
95th percentile latency:
```promql
histogram_quantile(0.95, sum(rate(demo_http_request_duration_seconds_bucket[5m])) by (le))
```

## Troubleshooting
- Jenkins cannot find kubectl/Terraform: install on the agent and check PATH.
- Terraform cannot connect: Jenkins agent needs the correct kubeconfig and Minikube context.
- ImagePullBackOff: check Docker Hub username/tag and repository visibility/credentials.
- HPA has unknown metrics: enable metrics-server and wait for metrics; `kubectl top pods -n cicd-demo` should work.
- Prometheus target down: verify app pods/service and `/metrics` endpoint.
- Trivy fails: review findings and patch vulnerable dependencies/base image rather than blindly ignoring them.

## Production hardening
This is a local learning project, not production-ready. Add Kubernetes Secrets, TLS/Ingress, RBAC, network policies, persistent monitoring storage, remote Terraform state/locking, image digest pinning, SBOM/signing, backups, and an approval gate. Never commit passwords or tokens.

## Interview explanation
"A developer push to GitHub triggers Jenkins. Jenkins checks out the code, runs unit tests, builds a Docker image, scans it with Trivy and pushes a commit-tagged image to Docker Hub. Terraform provisions the Kubernetes namespace, then Jenkins updates the Kubernetes Deployment and waits for a successful rolling rollout. Kubernetes runs multiple replicas with health checks and autoscaling. Prometheus collects app metrics and Grafana visualizes request rate and latency."
