## ACL

variable "acl" {
  description = "Tsuru App Acls"

  type = object({
    # service_name  = string
    # service_instance = string

    apps  = optional(list(string), [])
    pools = optional(list(string), [])

    ## IP / CIDR
    cidr_ranges = optional(list(object({
      cidr = string

      ports = optional(list(object({
        number   = number
        protocol = string
      })))
    })), [])

    ## DNS
    domains = optional(list(object({
      dns = string

      ports = optional(list(object({
        number   = number
        protocol = string
      })))
    })), [])

    ## RPPAS
    rpaas_instances = optional(list(object({
      service_name     = string
      service_instance = string
    })), [])

  })

  default = {
    service_name     = "acl"
    service_instance = null

    apps            = []
    cidr_ranges     = []
    domains         = []
    pools           = []
    rpaas_instances = []
  }
}
