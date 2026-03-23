variable "rpaas_list" {
  type = list(
    object({
      service_name = string
      name         = string

      autoscale = object({
        min_replicas                      = optional(number, 2)
        max_replicas                      = number
        target_cpu_utilization_percentage = optional(number, 60)
      })

      create_file = object({
        destination_dir = optional(string)
        enable          = bool
      })

      routes = optional(list(
        object({
          path        = optional(string)
          destination = optional(string)
          https_only  = optional(bool, true)

          content      = optional(string)
          file_content = optional(string)

          template_file = optional(object({
            path = string
            vars = map(any)
          }))

          filename = optional(string)
        })
      ))

      extra_files = optional(list(
        object({
          name         = string
          content      = optional(string)
          file_content = optional(string)

          template_file = optional(object({
            path = string
            vars = map(any)
          }))
        })
      ))

      blocks = optional(list(
        object({
          name         = string
          content      = optional(string)
          file_content = optional(string)

          template_file = optional(object({
            path = string
            vars = map(any)
          }))
        })
      ))

      acls = optional(list(
        object({
          host = string
          port = optional(number, 443)
        })
      ))

  }))

  description = "Rpaas"
  default     = []
}
