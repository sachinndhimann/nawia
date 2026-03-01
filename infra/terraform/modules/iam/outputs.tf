output "ecs_task_execution_role_arn" {
  value = aws_iam_role.ecs_task_execution.arn
}

output "ecs_task_role_arn" {
  value = aws_iam_role.ecs_task.arn
}

output "github_dev_role_arn" {
  value = aws_iam_role.github_dev.arn
}

output "github_prod_role_arn" {
  value = aws_iam_role.github_prod.arn
}
