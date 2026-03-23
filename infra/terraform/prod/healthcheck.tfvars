## healthcheck

healthcheck = {
  groups = []

  urls = [
    {
      url             = "https://api.botx.example.com/healthcheck"
      expected_string = "working"
      comment         = "Healthcheck BotX"
    },
  ]

  watchers = []

}