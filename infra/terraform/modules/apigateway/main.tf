resource "aws_apigatewayv2_api" "this" {
  count         = var.enabled ? 1 : 0
  name          = "${var.name}-http-api"
  protocol_type = "HTTP"
}

resource "aws_apigatewayv2_integration" "alb" {
  count                  = var.enabled ? 1 : 0
  api_id                 = aws_apigatewayv2_api.this[0].id
  integration_type       = "HTTP_PROXY"
  integration_method     = "ANY"
  integration_uri        = "http://${var.alb_dns_name}"
  payload_format_version = "1.0"
}

resource "aws_apigatewayv2_route" "proxy" {
  count     = var.enabled ? 1 : 0
  api_id    = aws_apigatewayv2_api.this[0].id
  route_key = "ANY /{proxy+}"
  target    = "integrations/${aws_apigatewayv2_integration.alb[0].id}"
}

resource "aws_apigatewayv2_stage" "default" {
  count       = var.enabled ? 1 : 0
  api_id      = aws_apigatewayv2_api.this[0].id
  name        = "$default"
  auto_deploy = true
}
