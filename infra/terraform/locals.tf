locals {
  rpaas_list = var.rpaas_list == null ? tomap({}) : {
    for rpaas in toset(var.rpaas_list) : format("%s::%s", rpaas.service_name, rpaas.name) => rpaas
  }
}
