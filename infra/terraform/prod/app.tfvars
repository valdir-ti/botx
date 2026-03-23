## App

app_name        = "home-botx-app-prod"
app_description = "home-botx-app PROD"
app_platform    = "python"
app_plan        = "c0.5m1"

// Define cname
app_cnames = [
  "api.botx.example.com",
]

// Variaveis de ambiente publicas da app
app_environment_variables = {
  "APP_PORT" = "8888",
}

// Define a quantidade de units
app_units = []

// Configura o autoscale de app
app_autoscale = [
  {
    process     = "web"
    min_units   = 2
    max_units   = 40
    cpu_average = 60
    schedule = [
      {
        min_replicas = 6
        start        = "0 18 * * 0"
        end          = "0 22 * * 0"
      },
    ]
  },
]
