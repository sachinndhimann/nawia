output "api_endpoint" {
  value = var.enabled ? aws_apigatewayv2_api.this[0].api_endpoint : null
}
