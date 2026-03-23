terraform {
  required_version = ">= 1.7.4"
  backend "http" {}
}

# Module tsuru_app
module "tsuru_app" {

  # Substitua pelo módulo Tsuru da sua organização.
  source = "git::https://gitlab.example.com/your-org/terraform-tsuru-modules.git//modules/tsuru_app_full?ref=v1.0.0"

  env               = var.env
  project_name      = var.project_name
  team_owner        = var.team_owner
  pool              = var.pool
  teams             = var.teams
  tags              = var.tags
  restart_on_update = var.restart_on_update

  # App
  app_name                          = var.app_name
  app_platform                      = var.app_platform
  app_plan                          = var.app_plan
  app_description                   = var.app_description
  app_plan_process                  = var.app_plan_process
  app_deploy_image                  = var.app_deploy_image
  app_metadata                      = var.app_metadata
  app_default_router                = var.app_default_router
  app_tags                          = var.app_tags
  app_cnames                        = var.app_cnames
  app_environment_variables         = var.app_environment_variables
  app_private_environment_variables = var.app_private_environment_variables
  app_units                         = var.app_units
  app_autoscale                     = var.app_autoscale
  app_routers                       = var.app_routers

  # Google Secret Manager - App Envs
  # Habilita as Variaveis de ambiente da app pelo Google Secret Manager
  gcp_project_id                                = var.gcp_project_id
  enable_gcp_private_envs                       = var.enable_gcp_private_envs
  enable_gcp_public_envs                        = var.enable_gcp_public_envs
  full_management_of_user_environment_variables = var.full_management_of_user_environment_variables

  # ACL
  acl = var.acl

  # Healthcheck
  healthcheck = var.healthcheck

  # Service Instances
  service_instances            = var.service_instances
  service_instances_only_binds = var.service_instances_only_binds

  # Volumes
  volumes            = var.volumes
  volumes_only_binds = var.volumes_only_binds
}
