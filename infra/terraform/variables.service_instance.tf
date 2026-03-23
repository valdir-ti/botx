## SERVICE INSTANCE

variable "service_instances" {
  type = list(
    object({
      service_name = string
      name         = string
      description  = optional(string)

      plan       = optional(string)
      parameters = optional(map(string), {})

      pool               = optional(string)
      tags               = optional(list(string), [])
      unbind_on_delete   = optional(bool)
      wait_for_up_status = optional(bool)
    })
  )

  description = "Service Instances"
  default     = []
}

variable "service_instances_only_binds" {
  type = list(
    object({
      service_name     = string
      service_instance = string
    })
  )

  description = "Service Instances Only Binds"
  default     = []
}
