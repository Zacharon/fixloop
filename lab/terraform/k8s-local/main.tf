# Real Terraform against the local cluster: no cloud account, no cost.
terraform {
  required_version = ">= 1.11.0, < 2.0.0"
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = ">= 2.30.0, < 4.0.0"
    }
  }
}

provider "kubernetes" {
  config_path    = "~/.kube/config"
  config_context = "cloudlab"
}

variable "team" {
  type    = string
  default = "team-a"
}

variable "max_pods" {
  type    = number
  default = 5
  validation {
    condition     = var.max_pods > 0 && var.max_pods <= 20
    error_message = "This laptop has room for 1 to 20 pods."
  }
}

resource "kubernetes_namespace_v1" "team" {
  metadata {
    name   = var.team
    labels = { "managed-by" = "terraform", "pod-security.kubernetes.io/enforce" = "restricted" }
  }
}

resource "kubernetes_resource_quota_v1" "team" {
  metadata {
    name      = var.team
    namespace = kubernetes_namespace_v1.team.metadata[0].name
  }
  spec {
    hard = { pods = tostring(var.max_pods), "limits.memory" = "512Mi" }
  }
}

resource "kubernetes_limit_range_v1" "team" {
  metadata {
    name      = "defaults"
    namespace = kubernetes_namespace_v1.team.metadata[0].name
  }
  spec {
    limit {
      type            = "Container"
      default         = { memory = "64Mi" }
      default_request = { cpu = "10m", memory = "32Mi" }
    }
  }
}

output "namespace" { value = kubernetes_namespace_v1.team.metadata[0].name }
