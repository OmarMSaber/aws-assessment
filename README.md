# Unleash Live — AWS DevOps Skill Assessment

Multi-region AWS infrastructure deployed via Terraform, with a CI/CD pipeline and automated integration tests.

## Architecture

> See also: [`docs/architecture.mermaid`](docs/architecture.mermaid) for the source Mermaid diagram.

```mermaid
architecture-beta
    group cognito(cloud)[Cognito Auth]
    group useast(cloud)[US East 1 Stack]
    group euwest(cloud)[EU West 1 Stack]
    group target(cloud)[Unleash Live]

    service pool(server)[User Pool] in cognito
    service testuser(internet)[Test User] in cognito

    service apigw1(internet)[API Gateway] in useast
    service greeter1(server)[Greeter Lambda] in useast
    service dispatch1(server)[Dispatcher Lambda] in useast
    service ddb1(database)[DynamoDB] in useast
    service ecs1(server)[ECS Fargate] in useast

    service apigw2(internet)[API Gateway] in euwest
    service greeter2(server)[Greeter Lambda] in euwest
    service dispatch2(server)[Dispatcher Lambda] in euwest
    service ddb2(database)[DynamoDB] in euwest
    service ecs2(server)[ECS Fargate] in euwest

    service sns(server)[SNS Topic] in target

    testuser:R --> L:pool
    pool:B --> T:apigw1
    pool:B --> T:apigw2

    apigw1:B --> T:greeter1
    apigw1:B --> T:dispatch1
    greeter1:R --> L:ddb1
    dispatch1:B --> T:ecs1

    apigw2:B --> T:greeter2
    apigw2:B --> T:dispatch2
    greeter2:R --> L:ddb2
    dispatch2:B --> T:ecs2

    greeter1:B --> T:sns
    ecs1:B --> T:sns
    greeter2:B --> T:sns
    ecs2:B --> T:sns
```

<details>
<summary>ASCII fallback (for non-Mermaid renderers)</summary>

```
                              us-east-1 (Primary)
                         ┌──────────────────────────┐
                         │   Cognito User Pool       │
                         │   + Client + Test User    │
                         └───────────┬──────────────┘
                                     │ JWT
               ┌─────────────────────┼─────────────────────┐
               ▼                                           ▼
        us-east-1 Stack                             eu-west-1 Stack
   ┌──────────────────────┐                    ┌──────────────────────┐
   │  API Gateway (HTTP)  │                    │  API Gateway (HTTP)  │
   │   GET /greet  → λ1   │                    │   GET /greet  → λ1   │
   │   POST /dispatch → λ2│                    │   POST /dispatch → λ2│
   ├──────────────────────┤                    ├──────────────────────┤
   │  DynamoDB: Greeting  │                    │  DynamoDB: Greeting  │
   │  Logs (PAY_PER_REQ)  │                    │  Logs (PAY_PER_REQ)  │
   ├──────────────────────┤                    ├──────────────────────┤
   │  ECS Fargate Cluster │                    │  ECS Fargate Cluster │
   │  (256 CPU / 512 MEM) │                    │  (256 CPU / 512 MEM) │
   │  Public subnet only  │                    │  Public subnet only  │
   └──────────┬───────────┘                    └──────────┬───────────┘
              │                                           │
              └─────────────┐            ┌────────────────┘
                            ▼            ▼
              arn:aws:sns:us-east-1:637226132752:
              Candidate-Verification-Topic
```
</details>

## Project Structure

```
.
├── providers.tf                     # Terraform + AWS provider config
├── variables.tf                     # Root input variables
├── outputs.tf                       # Root outputs (API URLs, Cognito IDs)
├── cognito.tf                       # Cognito User Pool + Client + Test User
├── main.tf                          # Module calls (us-east-1 + eu-west-1)
├── backend.tf                       # Remote state config (commented out)
├── terraform.tfvars.example         # Example variable values
├── modules/
│   └── regional-stack/              # Reusable per-region module
│       ├── variables.tf             # Module inputs
│       ├── outputs.tf               # Module outputs
│       ├── vpc.tf                   # VPC, subnets, IGW (public only)
│       ├── dynamodb.tf              # GreetingLogs table
│       ├── iam.tf                   # IAM roles (least-privilege)
│       ├── lambda.tf                # Greeter + Dispatcher Lambdas
│       ├── api_gateway.tf           # HTTP API + JWT Authorizer
│       ├── ecs.tf                   # ECS Cluster + Fargate Task Definition
│       └── cloudwatch.tf            # Log groups (7-day retention)
├── lambdas/
│   ├── greeter/index.py             # Lambda 1: DDB write + SNS publish
│   └── dispatcher/index.py          # Lambda 2: ECS RunTask trigger
├── scripts/
│   ├── test.py                      # Automated integration test script
│   └── requirements.txt             # Python test dependencies
├── .github/
│   └── workflows/
│       └── deploy.yml               # CI/CD pipeline definition
└── README.md
```

## Multi-Region Provider Strategy

Terraform's **aliased providers** pattern is used:

```hcl
provider "aws" {
  region = "us-east-1"
  alias  = "us_east_1"
}

provider "aws" {
  region = "eu-west-1"
  alias  = "eu_west_1"
}
```

The `modules/regional-stack` module is called **twice** with different providers:

```hcl
module "region_us_east_1" {
  source    = "./modules/regional-stack"
  providers = { aws = aws.us_east_1 }
  region    = "us-east-1"
  # ...
}

module "region_eu_west_1" {
  source    = "./modules/regional-stack"
  providers = { aws = aws.eu_west_1 }
  region    = "eu-west-1"
  # ...
}
```

Cognito is provisioned **only in us-east-1** and shared across both regions via the JWT authorizer's `issuer` URL.

## Prerequisites

- [Terraform](https://developer.hashicorp.com/terraform/install) >= 1.5.0
- [AWS CLI](https://docs.aws.amazon.com/cli/latest/userguide/install-cliv2.html) v2
- Python 3.10+
- AWS account with sufficient permissions (IAM, Lambda, API Gateway, ECS, DynamoDB, Cognito, VPC, CloudWatch, SNS)

## Manual Deployment

### 1. Configure Variables

```bash
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your actual values:
#   email              = "your_actual_email@example.com"
#   github_repo        = "https://github.com/yourusername/aws-assessment"
#   test_user_password = "YourSecureP@ss1"
```

### 2. Initialize & Deploy

```bash
# Initialize Terraform (downloads providers + modules)
terraform init

# Preview changes
terraform plan

# Apply infrastructure
terraform apply
```

### 3. Note the Outputs

After `terraform apply`, note the outputs:

```
cognito_user_pool_id = "us-east-1_xxxxxxxx"
cognito_client_id    = "xxxxxxxxxxxxxxxxxxxxxxxxxx"
us_east_1_api_url    = "https://xxx.execute-api.us-east-1.amazonaws.com"
eu_west_1_api_url    = "https://xxx.execute-api.eu-west-1.amazonaws.com"
```

## Running the Test Script

### 1. Install Dependencies

```bash
pip install -r scripts/requirements.txt
```

### 2. Set Environment Variables

```bash
# From terraform output (or copy from the test_command output)
export COGNITO_POOL_ID="us-east-1_xxxxxxxx"
export COGNITO_CLIENT_ID="xxxxxxxxxxxxxxxxxxxxxxxxxx"
export TEST_USERNAME="your_actual_email@example.com"
export TEST_PASSWORD="YourSecureP@ss1"
export API_URL_US_EAST_1="https://xxx.execute-api.us-east-1.amazonaws.com"
export API_URL_EU_WEST_1="https://xxx.execute-api.eu-west-1.amazonaws.com"
```

### 3. Run Tests

```bash
python3 scripts/test.py
```

The script will:
1. Authenticate with Cognito and obtain a JWT
2. Concurrently call `GET /greet` in both regions → triggers Lambda SNS publish
3. Concurrently call `POST /dispatch` in both regions → triggers ECS Fargate SNS publish
4. Assert region correctness and report latency comparison

Expected output:
```
  [PASS] GET /greet [us-east-1]     — 120.5 ms
  [PASS] GET /greet [eu-west-1]     — 280.3 ms
  [PASS] POST /dispatch [us-east-1] — 450.2 ms
  [PASS] POST /dispatch [eu-west-1] — 620.1 ms
  ALL TESTS PASSED
```

## CI/CD Pipeline

Defined in `.github/workflows/deploy.yml` with 5 stages:

| Stage | Trigger | What it does |
|-------|---------|-------------|
| **Lint & Validate** | Push / PR | `terraform fmt -check` + `terraform validate` |
| **Security Scan** | Push / PR | tfsec + checkov static analysis |
| **Plan** | Push / PR | `terraform plan` (requires AWS creds) |
| **Deploy** | Push to main | `terraform apply -auto-approve` |
| **Integration Test** | Post-deploy | Runs `scripts/test.py` |

### Required GitHub Secrets

| Secret | Description |
|--------|-------------|
| `AWS_ACCESS_KEY_ID` | AWS IAM access key |
| `AWS_SECRET_ACCESS_KEY` | AWS IAM secret key |
| `EMAIL` | Your email address |
| `GITHUB_REPO` | Your repository URL |
| `TEST_USER_PASSWORD` | Cognito test user password |

> **Note**: Cognito Pool ID, Client ID, and API Gateway URLs are **not** stored as secrets.
> The deploy job captures them from `terraform output` and passes them to the
> integration-test job via GitHub Actions `outputs` — no manual bootstrapping needed.

## Cost Optimization Design

| Decision | Savings |
|----------|---------|
| **Public subnets only** — no NAT Gateway | ~$64/mo (2 regions × $32/mo) |
| **Fargate minimum specs** — 256 CPU / 512 MEM | Minimum billing per task run |
| **DynamoDB PAY_PER_REQUEST** | No idle capacity cost |
| **Lambda 128 MB** | Minimum memory allocation |
| **Container Insights disabled** | No extra CloudWatch costs |
| **7-day log retention** | Reduced CloudWatch storage |
| **Run-and-exit ECS task** | No persistent compute |

## Security Design

- **IAM least-privilege**: Each role has scoped permissions (specific table ARN, topic ARN, log group ARN)
- **No wildcard (`*`) resources** in any IAM policy
- **JWT authentication** on all API endpoints via Cognito authorizer
- **Security group restricted** to HTTPS egress only (port 443)
- **Sensitive variables** marked with `sensitive = true`
- **Point-in-time recovery** enabled on DynamoDB

## Tear Down

```bash
terraform destroy
```

⚠️ **Important**: Destroy infrastructure immediately after running tests to avoid ongoing charges.

## License

This project is a skill assessment submission for Unleash Live.
