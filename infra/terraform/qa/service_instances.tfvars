## SERVICE INSTANCES

// Cria os servicos e faz bind dos mesmos
#service_instances = [
#  {
#    service_name = "acl"
#    name         = "acl-home-botx-app-qa"
#    description  = "ACL"
#    plan         = ""
#  },
#  {
#    service_name = "healthcheck"
#    name         = "healthcheck-home-botx-app-qa"
#    description  = "HC"
#    plan         = ""
#  },
#]## VOLUMES

variable "volumes" {
  type = list(
    object({
      name    = optional(string)
      plan    = string
      options = optional(map(string))

      bind_app = object({
        mount_point = string
        read_only   = optional(bool, false)
      })

    })
  )

  description = "Volumes"
  default     = []
}

variable "volumes_only_binds" {
  type = list(
    object({
      volume      = string
      mount_point = string
      read_only   = optional(bool, false)
    })
  )

  description = "Volumes Ony Binds"
  default     = []
}


// Usado quando precisa somente de fazer o bind
service_instances_only_binds = [
  {
    service_name     = "acl"
    service_instance = "acl-home-botx-app-qa"
  },
  {
    service_name     = "healthcheck"
    service_instance = "healthcheck-home-botx-app-qa"
  },
]