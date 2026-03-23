acl = {
  apps  = []
  pools = []

  ## DNS
  domains = [
    {
      dns   = "github.com"
      ports = []
    },
    {
      dns   = "gitlab.com"
      ports = []
    },
    {
      dns   = "gitlab.example.com"
      ports = []
    },
  ]

  ## RPAAS
  rpaas_instances = []

}
