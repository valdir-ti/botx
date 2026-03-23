## APP

variable "app_name" {
  nullable    = false
  description = "App Name"
}

variable "app_platform" {
  nullable    = false
  description = "App Platform"
}

variable "app_plan" {
  description = "App Plan Name"
}

variable "app_description" {
  description = "App Description"
  default     = null
}

variable "app_deploy_image" {
  description = "Deploy Docker Image"
  default     = "docker.io/tsuru/python:latest"
}

variable "app_metadata" {
  type = object({
    labels      = map(string)
    annotations = map(string)
  })
  default = {
    labels      = null
    annotations = null
  }
}

variable "app_default_router" {
  description = "Default Router Name"
  default     = null
}

variable "app_tags" {
  type        = list(string)
  description = "App Tags"
  default     = []
}

variable "app_cnames" {
  type        = list(string)
  description = "Cnames to app"
  default     = []
}

variable "app_plan_process" {
  description = "Plan per App Process."
  type = list(
    object(
      {
        name = string
        plan = string
      }
    )
  )
  default = []
}

## ENVS

variable "full_management_of_user_environment_variables" {
  type        = bool
  description = "Use true to manage all user environment variables."
  default     = false
}

variable "app_environment_variables" {
  type        = map(string)
  description = "Public Envs"
  default     = {}
}

variable "app_private_environment_variables" {
  type        = map(string)
  description = "Private Envs"
  sensitive   = true
  default     = {}
}

## UNITS

variable "app_units" {
  type = list(object({
    process     = optional(string, "web")
    version     = optional(number)
    units_count = number
  }))

  description = "Tsuru Application Units"
  default     = []
}

## Autoscale

variable "app_autoscale" {
  type = list(
    object({
      process = optional(string, "web")

      min_units = optional(number, 2)
      max_units = number

      cpu_average = optional(number, 60)

      schedule = optional(list(object({
        end          = optional(string)
        min_replicas = optional(number)
        start        = optional(string)
        timezone     = optional(string, "UTC")
      })), [])

      prometheus = optional(list(object({
        custom_address = optional(string)
        name           = string
        query          = string
        threshold      = number
      })), [])

    })
  )

  description = "Tsuru Application Autoscale"
  default     = []
}

## Routers

variable "app_routers" {
  type = list(
    object({
      name    = string
      options = optional(map(string))
    })
  )

  description = "Tsuru Application Router"
  default     = []
}
