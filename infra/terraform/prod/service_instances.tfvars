## SERVICE INSTANCES

// Cria os servicos e faz bind dos mesmos
service_instances = [
  {
    service_name = "acl"
    name         = "acl-home-botx-app-prod"
    description  = "ACL"
    plan         = ""

    wait_for_up_status = false
  },
  {
    service_name = "healthcheck"
    name         = "healthcheck-home-botx-app-prod"
    description  = "HC"
    plan         = ""

    wait_for_up_status = false
  },
  ,
  {
    service_name     = "tsuru-dbaas"
    name             = "redis_botx"
    description      = "redis da app botx-prod"
    plan             = "redis-sentinel-persisted-6-2-prd-gcp-tsuru-us-east1-prd-gcp-tsuru-us-east1"
    unbind_on_delete = true
  },
]

// Usado quando precisa somente de fazer o bind
service_instances_only_binds = []
