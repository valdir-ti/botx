## healthcheck

variable "healthcheck" {
  description = "Tsuru Healthcheck"

  type = object({
    # service_name  = optional(string, "healthcheck")
    # service_instance = string

    groups = optional(list(string))

    watchers = optional(list(object({
      email    = string
      password = string
    })))

    urls = list(object({
      url             = string
      expected_string = optional(string, "WORKING")
      comment         = string
    }))

  })

  default = {
    service_name     = "healthcheck"
    service_instance = ""

    groups   = []
    urls     = []
    watchers = []
  }
}
