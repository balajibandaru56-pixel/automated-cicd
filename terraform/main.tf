provider "kubernetes" { config_path = pathexpand(var.kubeconfig_path) }
resource "kubernetes_namespace" "app" {
  metadata {
    name = var.namespace
    labels = { managed-by = "terraform", project = "automated-cicd-demo" }
  }
}
