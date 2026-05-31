data "aws_iam_policy_document" "step_functions_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["states.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "step_functions" {
  name               = "${local.name}-step-functions"
  assume_role_policy = data.aws_iam_policy_document.step_functions_assume_role.json
  tags               = local.tags
}

data "aws_iam_policy_document" "step_functions" {
  statement {
    actions   = ["lambda:InvokeFunction"]
    resources = [aws_lambda_function.worker.arn]
  }

  statement {
    actions   = ["sqs:SendMessage"]
    resources = [aws_sqs_queue.approval.arn]
  }
}

resource "aws_iam_role_policy" "step_functions" {
  role   = aws_iam_role.step_functions.id
  policy = data.aws_iam_policy_document.step_functions.json
}

resource "aws_sfn_state_machine" "recommendation_approval" {
  name     = "${local.name}-recommendation-approval"
  role_arn = aws_iam_role.step_functions.arn

  definition = jsonencode({
    Comment = "Queue a workflow recommendation for explicit human approval."
    StartAt = "QueueApproval"
    States = {
      QueueApproval = {
        Type     = "Task"
        Resource = "arn:aws:states:::sqs:sendMessage.waitForTaskToken"
        Parameters = {
          QueueUrl = aws_sqs_queue.approval.url
          MessageBody = {
            recommendation = "$"
            taskToken      = "$$.Task.Token"
          }
        }
        TimeoutSeconds = 86400
        End            = true
      }
    }
  })

  tags = local.tags
}

