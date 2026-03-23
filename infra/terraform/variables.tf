## Global

variable "project_name" {
  nullable    = false
  description = "Project Name"
}

variable "gcp_project_id" {
  description = "Google Cloud Project ID"
  default     = null
}

variable "env" {
  nullable    = false
  description = "Env Name"
}

variable "team_owner" {
  nullable    = false
  description = "Team Owner"
}

variable "tags" {
  type        = list(string)
  description = "App Tags"
  default     = []
}

variable "teams" {
  type        = list(string)
  description = "Teams to grant"
  default     = []
}

variable "restart_on_update" {
  type        = bool
  description = "restart on update"
  default     = true
}

variable "pool" {
  nullable    = false
  description = "Pool Name"
}

## GCP SECRET MANAGER

variable "enable_gcp_private_envs" {
  type        = bool
  description = "enable gcp secret manager private envs"
  default     = false
}

variable "enable_gcp_public_envs" {
  type        = bool
  description = "enable gcp secret manager public envs"
  default     = false
}
