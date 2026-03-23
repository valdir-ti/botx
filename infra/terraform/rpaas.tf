module "rpaas" {
  source = "git::https://gitlab.example.com/your-org/terraform-rpaas-modules.git//modules/rpaas_full?ref=v1.0.0"

  for_each = local.rpaas_list

  env          = var.env
  service_name = each.value.service_name
  instance     = each.value.name

  autoscale = each.value.autoscale
  acls      = each.value.acls

  blocks = each.value.blocks
  routes = each.value.routes

  extra_files = each.value.extra_files

  create_file = each.value.create_file

  depends_on = [
    module.tsuru_app,
  ]
}
