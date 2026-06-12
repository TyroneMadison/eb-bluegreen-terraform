output "eb_environment_url" {
  value = aws_elastic_beanstalk_environment.blue.endpoint_url
}

output "secret_arn" {
  value = aws_secretsmanager_secret.app_secret.arn
}

output "blue_cname" {
  value = aws_elastic_beanstalk_environment.blue.cname
}

output "green_cname" {
  value = aws_elastic_beanstalk_environment.green.cname
}