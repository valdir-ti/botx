## App

app_name        = "home-botx-app-qa"
app_description = "botx-app QA"
app_platform    = "static"
app_plan        = "c0.1m0.2"

// Define cname
app_cnames = []

// Routers da app
app_routers = []

// Variaveis de ambiente publicas da app
app_environment_variables = {
  "APP_PORT" = "8888",
}

// Define a quantidade de units
app_units = [
  {
    process     = "web"
    units_count = 2
  }
]

// Configura o autoscale de app
app_autoscale = []

// Configura metadata
app_metadata = {
  labels = {}
  annotations = {
    "prometheus.io/scrape" = "false"
  }
}
