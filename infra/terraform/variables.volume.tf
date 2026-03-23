## VOLUMES

variable "volumes" {
  type = list(
    object({
      name    = string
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
