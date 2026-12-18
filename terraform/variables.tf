variable "namespace" {
  description = "Kubernetes namespace for the application"
  type        = string
  default     = "cicd-demo"
}

variable "kubeconfig_path" {
  description = "Path to kubeconfig used by Terraform"
  type        = string
  default     = "~/.kube/config"
}
