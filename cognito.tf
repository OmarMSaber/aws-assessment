resource "aws_cognito_user_pool" "main" {
  provider = aws.us_east_1
  name     = "unleash-assessment-pool"

  password_policy {
    minimum_length    = 8
    require_uppercase = true
    require_lowercase = true
    require_numbers   = true
    require_symbols   = false
  }

  schema {
    name                     = "email"
    attribute_data_type      = "String"
    required                 = true
    mutable                  = true
    developer_only_attribute = false

    string_attribute_constraints {
      min_length = 1
      max_length = 256
    }
  }

  auto_verified_attributes = ["email"]
  username_attributes      = ["email"]

  account_recovery_setting {
    recovery_mechanism {
      name     = "verified_email"
      priority = 1
    }
  }

  admin_create_user_config {
    allow_admin_create_user_only = false
  }
}

resource "aws_cognito_user_pool_client" "client" {
  provider     = aws.us_east_1
  name         = "assessment-client"
  user_pool_id = aws_cognito_user_pool.main.id

  explicit_auth_flows = [
    "ALLOW_USER_PASSWORD_AUTH",
    "ALLOW_REFRESH_TOKEN_AUTH",
  ]

  generate_secret = false

  id_token_validity      = 1
  access_token_validity  = 1
  refresh_token_validity = 30

  token_validity_units {
    id_token      = "hours"
    access_token  = "hours"
    refresh_token = "days"
  }
}

resource "null_resource" "cognito_test_user" {
  depends_on = [
    aws_cognito_user_pool.main,
    aws_cognito_user_pool_client.client,
  ]

  triggers = {
    user_pool_id = aws_cognito_user_pool.main.id
    email        = var.email
  }

  provisioner "local-exec" {
    interpreter = ["bash", "-c"]

    environment = {
      USER_POOL_ID = aws_cognito_user_pool.main.id
      EMAIL        = var.email
      PASSWORD     = var.test_user_password
    }

    command = <<-EOT
      set -euo pipefail

      echo "[cognito] Creating test user in pool $USER_POOL_ID ..."
      if aws cognito-idp admin-create-user \
           --user-pool-id "$USER_POOL_ID" \
           --username "$EMAIL" \
           --user-attributes Name=email,Value="$EMAIL" Name=email_verified,Value=true \
           --message-action SUPPRESS \
           --region us-east-1 2>&1; then
        echo "[cognito] User created successfully."
      else
        STATUS=$?
        if aws cognito-idp admin-get-user \
             --user-pool-id "$USER_POOL_ID" \
             --username "$EMAIL" \
             --region us-east-1 >/dev/null 2>&1; then
          echo "[cognito] User already exists — continuing."
        else
          echo "[cognito] ERROR: Failed to create user (exit $STATUS)" >&2
          exit 1
        fi
      fi

      aws cognito-idp admin-set-user-password \
        --user-pool-id "$USER_POOL_ID" \
        --username "$EMAIL" \
        --password "$PASSWORD" \
        --permanent \
        --region us-east-1

      echo "[cognito] Test user ready."
    EOT
  }
}
