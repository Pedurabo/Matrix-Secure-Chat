
# ===================================================================
# SECURE CHAT AI - INFRASTRUCTURE AS CODE
# Three-Silo Architecture: Development, Delivery, Security
# Technologies: Terraform, Kubernetes, AWS/GCP/Azure Multi-Cloud
# ===================================================================

terraform {
  required_version = ">= 1.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.20"
    }
    helm = {
      source  = "hashicorp/helm"
      version = "~> 2.10"
    }
    docker = {
      source  = "kreuzwerker/docker"
      version = "~> 3.0"
    }
  }

  backend "s3" {
    bucket         = "secure-chat-ai-terraform-state"
    key            = "infrastructure/terraform.tfstate"
    region         = "us-west-2"
    encrypt        = true
    dynamodb_table = "terraform-state-lock"
  }
}

# ===================================================================
# PROVIDER CONFIGURATIONS
# ===================================================================

provider "aws" {
  region = var.aws_region
  
  default_tags {
    tags = {
      Project     = "secure-chat-ai"
      Environment = var.environment
      ManagedBy   = "terraform"
      Owner       = "devops-team"
      CostCenter  = "engineering"
    }
  }
}

provider "kubernetes" {
  host                   = module.eks.cluster_endpoint
  cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
  exec {
    api_version = "client.authentication.k8s.io/v1beta1"
    command     = "aws"
    args        = ["eks", "get-token", "--cluster-name", module.eks.cluster_name]
  }
}

provider "helm" {
  kubernetes {
    host                   = module.eks.cluster_endpoint
    cluster_ca_certificate = base64decode(module.eks.cluster_certificate_authority_data)
    exec {
      api_version = "client.authentication.k8s.io/v1beta1"
      command     = "aws"
      args        = ["eks", "get-token", "--cluster-name", module.eks.cluster_name]
    }
  }
}

# ===================================================================
# LOCAL VALUES AND DATA SOURCES
# ===================================================================

locals {
  cluster_name = "${var.project_name}-${var.environment}-cluster"
  
  # Three-Silo Architecture Tags
  silo_tags = {
    development = {
      Silo        = "development"
      Purpose     = "model-training-research"
      AccessLevel = "internal"
    }
    delivery = {
      Silo        = "delivery"
      Purpose     = "deployment-operations"
      AccessLevel = "restricted"
    }
    security = {
      Silo        = "security"
      Purpose     = "compliance-monitoring"
      AccessLevel = "confidential"
    }
  }
}

data "aws_availability_zones" "available" {
  filter {
    name   = "opt-in-status"
    values = ["opt-in-not-required"]
  }
}

data "aws_caller_identity" "current" {}

# ===================================================================
# NETWORKING INFRASTRUCTURE
# ===================================================================

module "vpc" {
  source = "terraform-aws-modules/vpc/aws"
  version = "~> 5.0"

  name = "${var.project_name}-${var.environment}-vpc"
  cidr = var.vpc_cidr

  azs             = slice(data.aws_availability_zones.available.names, 0, 3)
  private_subnets = var.private_subnets
  public_subnets  = var.public_subnets

  enable_nat_gateway   = true
  enable_vpn_gateway   = false
  enable_dns_hostnames = true
  enable_dns_support   = true

  # Enhanced security for three-silo architecture
  enable_flow_log                      = true
  create_flow_log_cloudwatch_iam_role  = true
  create_flow_log_cloudwatch_log_group = true

  # Network ACLs for silo separation
  manage_default_network_acl = true
  default_network_acl_tags   = { Name = "${var.project_name}-${var.environment}-default-nacl" }

  public_subnet_tags = {
    "kubernetes.io/role/elb"                    = "1"
    "kubernetes.io/cluster/${local.cluster_name}" = "owned"
    Type = "public"
  }

  private_subnet_tags = {
    "kubernetes.io/role/internal-elb"           = "1"
    "kubernetes.io/cluster/${local.cluster_name}" = "owned"
    Type = "private"
  }

  tags = merge(var.common_tags, {
    "kubernetes.io/cluster/${local.cluster_name}" = "shared"
  })
}

# ===================================================================
# SECURITY GROUPS - LAYERED SECURITY
# ===================================================================

# Development Silo Security Group
resource "aws_security_group" "development_silo" {
  name_prefix = "${var.project_name}-dev-silo-"
  vpc_id      = module.vpc.vpc_id
  description = "Security group for development silo - model training and research"

  # Allow internal communication within development silo
  ingress {
    from_port   = 0
    to_port     = 65535
    protocol    = "tcp"
    cidr_blocks = [var.development_silo_cidr]
    description = "Internal development silo communication"
  }

  # ML model training ports
  ingress {
    from_port   = 8888
    to_port     = 8890
    protocol    = "tcp"
    cidr_blocks = [var.development_silo_cidr]
    description = "Jupyter/TensorBoard ports"
  }

  # PyTorch distributed training
  ingress {
    from_port   = 29500
    to_port     = 29510
    protocol    = "tcp"
    cidr_blocks = [var.development_silo_cidr]
    description = "PyTorch distributed training"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "All outbound traffic"
  }

  tags = merge(var.common_tags, local.silo_tags.development, {
    Name = "${var.project_name}-development-silo-sg"
  })
}

# Delivery Silo Security Group
resource "aws_security_group" "delivery_silo" {
  name_prefix = "${var.project_name}-delivery-silo-"
  vpc_id      = module.vpc.vpc_id
  description = "Security group for delivery silo - deployment and operations"

  # Application ports
  ingress {
    from_port   = 80
    to_port     = 80
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTP traffic"
  }

  ingress {
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
    description = "HTTPS traffic"
  }

  # Secure chat application ports
  ingress {
    from_port   = 8080
    to_port     = 8080
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
    description = "Chat server WebSocket"
  }

  ingress {
    from_port   = 8765
    to_port     = 8765
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
    description = "AI Bridge service"
  }

  # FastAPI/Flask serving ports
  ingress {
    from_port   = 8000
    to_port     = 8010
    protocol    = "tcp"
    cidr_blocks = [var.vpc_cidr]
    description = "API serving ports"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "All outbound traffic"
  }

  tags = merge(var.common_tags, local.silo_tags.delivery, {
    Name = "${var.project_name}-delivery-silo-sg"
  })
}

# Security Silo Security Group
resource "aws_security_group" "security_silo" {
  name_prefix = "${var.project_name}-security-silo-"
  vpc_id      = module.vpc.vpc_id
  description = "Security group for security silo - monitoring and compliance"

  # Monitoring and logging ports
  ingress {
    from_port   = 9090
    to_port     = 9090
    protocol    = "tcp"
    cidr_blocks = [var.security_silo_cidr]
    description = "Prometheus monitoring"
  }

  ingress {
    from_port   = 3000
    to_port     = 3000
    protocol    = "tcp"
    cidr_blocks = [var.security_silo_cidr]
    description = "Grafana dashboard"
  }

  ingress {
    from_port   = 5601
    to_port     = 5601
    protocol    = "tcp"
    cidr_blocks = [var.security_silo_cidr]
    description = "Kibana logs"
  }

  # Security scanning ports
  ingress {
    from_port   = 8200
    to_port     = 8200
    protocol    = "tcp"
    cidr_blocks = [var.security_silo_cidr]
    description = "Vault secrets management"
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
    description = "All outbound traffic"
  }

  tags = merge(var.common_tags, local.silo_tags.security, {
    Name = "${var.project_name}-security-silo-sg"
  })
}

# ===================================================================
# EKS CLUSTER WITH THREE-SILO NODE GROUPS
# ===================================================================

module "eks" {
  source = "terraform-aws-modules/eks/aws"
  version = "~> 19.0"

  cluster_name    = local.cluster_name
  cluster_version = var.kubernetes_version

  vpc_id                         = module.vpc.vpc_id
  subnet_ids                     = module.vpc.private_subnets
  cluster_endpoint_public_access = true
  cluster_endpoint_private_access = true

  # Enhanced security configuration
  cluster_encryption_config = {
    provider_key_arn = aws_kms_key.eks.arn
    resources        = ["secrets"]
  }

  cluster_enabled_log_types = ["api", "audit", "authenticator", "controllerManager", "scheduler"]

  # Development Silo Node Group - GPU-enabled for ML training
  eks_managed_node_groups = {
    development_silo = {
      name           = "development-silo"
      instance_types = ["g4dn.xlarge", "g4dn.2xlarge"]  # GPU instances for ML
      capacity_type  = "SPOT"  # Cost optimization for development
      
      min_size     = 1
      max_size     = 10
      desired_size = 2

      labels = merge(local.silo_tags.development, {
        "node-type" = "gpu-ml"
        "silo"      = "development"
      })

      taints = {
        dedicated = {
          key    = "silo"
          value  = "development"
          effect = "NO_SCHEDULE"
        }
      }

      vpc_security_group_ids = [aws_security_group.development_silo.id]
      subnet_ids            = module.vpc.private_subnets

      # GPU driver installation
      user_data_template_path = "scripts/gpu_user_data.sh"
    }

    # Delivery Silo Node Group - High availability for production
    delivery_silo = {
      name           = "delivery-silo"
      instance_types = ["c5.large", "c5.xlarge", "c5.2xlarge"]
      capacity_type  = "ON_DEMAND"  # Reliability for production
      
      min_size     = 2
      max_size     = 20
      desired_size = 3

      labels = merge(local.silo_tags.delivery, {
        "node-type" = "production"
        "silo"      = "delivery"
      })

      taints = {
        dedicated = {
          key    = "silo"
          value  = "delivery"
          effect = "NO_SCHEDULE"
        }
      }

      vpc_security_group_ids = [aws_security_group.delivery_silo.id]
      subnet_ids            = module.vpc.private_subnets
    }

    # Security Silo Node Group - Dedicated for monitoring and compliance
    security_silo = {
      name           = "security-silo"
      instance_types = ["m5.large", "m5.xlarge"]
      capacity_type  = "ON_DEMAND"
      
      min_size     = 1
      max_size     = 5
      desired_size = 2

      labels = merge(local.silo_tags.security, {
        "node-type" = "security"
        "silo"      = "security"
      })

      taints = {
        dedicated = {
          key    = "silo"
          value  = "security"
          effect = "NO_SCHEDULE"
        }
      }

      vpc_security_group_ids = [aws_security_group.security_silo.id]
      subnet_ids            = module.vpc.private_subnets
    }
  }

  # RBAC configuration for three-silo access control
  manage_aws_auth_configmap = true
  aws_auth_roles = [
    {
      rolearn  = aws_iam_role.development_silo_role.arn
      username = "development-silo"
      groups   = ["development-silo"]
    },
    {
      rolearn  = aws_iam_role.delivery_silo_role.arn
      username = "delivery-silo"
      groups   = ["delivery-silo", "system:masters"]
    },
    {
      rolearn  = aws_iam_role.security_silo_role.arn
      username = "security-silo"
      groups   = ["security-silo", "system:view"]
    }
  ]

  tags = var.common_tags
}

# ===================================================================
# KMS ENCRYPTION KEYS
# ===================================================================

resource "aws_kms_key" "eks" {
  description             = "EKS Secret Encryption Key"
  deletion_window_in_days = 7
  enable_key_rotation     = true

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-${var.environment}-eks-key"
  })
}

resource "aws_kms_alias" "eks" {
  name          = "alias/${var.project_name}-${var.environment}-eks"
  target_key_id = aws_kms_key.eks.key_id
}

# ===================================================================
# IAM ROLES FOR THREE-SILO ARCHITECTURE
# ===================================================================

# Development Silo IAM Role
resource "aws_iam_role" "development_silo_role" {
  name = "${var.project_name}-development-silo-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      },
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
        }
        Condition = {
          StringEquals = {
            "aws:PrincipalTag/Silo" = "development"
          }
        }
      }
    ]
  })

  tags = merge(var.common_tags, local.silo_tags.development)
}

# Delivery Silo IAM Role
resource "aws_iam_role" "delivery_silo_role" {
  name = "${var.project_name}-delivery-silo-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      },
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
        }
        Condition = {
          StringEquals = {
            "aws:PrincipalTag/Silo" = "delivery"
          }
        }
      }
    ]
  })

  tags = merge(var.common_tags, local.silo_tags.delivery)
}

# Security Silo IAM Role
resource "aws_iam_role" "security_silo_role" {
  name = "${var.project_name}-security-silo-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "ec2.amazonaws.com"
        }
      },
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          AWS = "arn:aws:iam::${data.aws_caller_identity.current.account_id}:root"
        }
        Condition = {
          StringEquals = {
            "aws:PrincipalTag/Silo" = "security"
          }
        }
      }
    ]
  })

  tags = merge(var.common_tags, local.silo_tags.security)
}

# ===================================================================
# STORAGE INFRASTRUCTURE
# ===================================================================

# S3 Buckets for different purposes
resource "aws_s3_bucket" "model_artifacts" {
  bucket = "${var.project_name}-${var.environment}-model-artifacts"
  
  tags = merge(var.common_tags, {
    Purpose = "ML model storage"
    Silo    = "development"
  })
}

resource "aws_s3_bucket" "application_assets" {
  bucket = "${var.project_name}-${var.environment}-app-assets"
  
  tags = merge(var.common_tags, {
    Purpose = "Application assets"
    Silo    = "delivery"
  })
}

resource "aws_s3_bucket" "security_logs" {
  bucket = "${var.project_name}-${var.environment}-security-logs"
  
  tags = merge(var.common_tags, {
    Purpose = "Security and audit logs"
    Silo    = "security"
  })
}

# Enable versioning and encryption
resource "aws_s3_bucket_versioning" "model_artifacts" {
  bucket = aws_s3_bucket.model_artifacts.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "model_artifacts" {
  bucket = aws_s3_bucket.model_artifacts.id

  rule {
    apply_server_side_encryption_by_default {
      kms_master_key_id = aws_kms_key.s3.arn
      sse_algorithm     = "aws:kms"
    }
    bucket_key_enabled = true
  }
}

# KMS key for S3 encryption
resource "aws_kms_key" "s3" {
  description             = "S3 bucket encryption key"
  deletion_window_in_days = 7
  enable_key_rotation     = true

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-${var.environment}-s3-key"
  })
}

# ===================================================================
# RDS POSTGRESQL FOR APPLICATION DATA
# ===================================================================

resource "aws_db_subnet_group" "main" {
  name       = "${var.project_name}-${var.environment}-db-subnet-group"
  subnet_ids = module.vpc.private_subnets

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-${var.environment}-db-subnet-group"
  })
}

resource "aws_db_instance" "postgresql" {
  identifier     = "${var.project_name}-${var.environment}-postgres"
  engine         = "postgres"
  engine_version = "15.4"
  instance_class = var.db_instance_class

  allocated_storage     = 100
  max_allocated_storage = 1000
  storage_type          = "gp3"
  storage_encrypted     = true
  kms_key_id           = aws_kms_key.rds.arn

  db_name  = var.db_name
  username = var.db_username
  password = var.db_password

  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name

  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "Sun:04:00-Sun:05:00"

  skip_final_snapshot       = false
  final_snapshot_identifier = "${var.project_name}-${var.environment}-postgres-final-snapshot"

  enabled_cloudwatch_logs_exports = ["postgresql"]

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-${var.environment}-postgres"
    Silo = "delivery"
  })
}

# RDS Security Group
resource "aws_security_group" "rds" {
  name_prefix = "${var.project_name}-rds-"
  vpc_id      = module.vpc.vpc_id

  ingress {
    from_port       = 5432
    to_port         = 5432
    protocol        = "tcp"
    security_groups = [aws_security_group.delivery_silo.id]
    description     = "PostgreSQL from delivery silo"
  }

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-rds-sg"
  })
}

# KMS key for RDS encryption
resource "aws_kms_key" "rds" {
  description             = "RDS encryption key"
  deletion_window_in_days = 7
  enable_key_rotation     = true

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-${var.environment}-rds-key"
  })
}

# ===================================================================
# ELASTICACHE REDIS FOR CACHING AND MEMORY
# ===================================================================

resource "aws_elasticache_subnet_group" "main" {
  name       = "${var.project_name}-${var.environment}-cache-subnet"
  subnet_ids = module.vpc.private_subnets

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-${var.environment}-cache-subnet"
  })
}

resource "aws_elasticache_replication_group" "redis" {
  replication_group_id         = "${var.project_name}-${var.environment}-redis"
  description                  = "Redis cluster for secure chat AI"
  
  node_type                    = var.redis_node_type
  port                         = 6379
  parameter_group_name         = "default.redis7"
  
  num_cache_clusters           = 3
  automatic_failover_enabled   = true
  multi_az_enabled            = true
  
  subnet_group_name           = aws_elasticache_subnet_group.main.name
  security_group_ids          = [aws_security_group.redis.id]
  
  at_rest_encryption_enabled  = true
  transit_encryption_enabled  = true
  auth_token                  = var.redis_auth_token
  
  log_delivery_configuration {
    destination      = aws_cloudwatch_log_group.redis.name
    destination_type = "cloudwatch-logs"
    log_format       = "text"
    log_type         = "slow-log"
  }

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-${var.environment}-redis"
    Silo = "delivery"
  })
}

# Redis Security Group
resource "aws_security_group" "redis" {
  name_prefix = "${var.project_name}-redis-"
  vpc_id      = module.vpc.vpc_id

  ingress {
    from_port       = 6379
    to_port         = 6379
    protocol        = "tcp"
    security_groups = [aws_security_group.delivery_silo.id, aws_security_group.development_silo.id]
    description     = "Redis from application silos"
  }

  tags = merge(var.common_tags, {
    Name = "${var.project_name}-redis-sg"
  })
}

resource "aws_cloudwatch_log_group" "redis" {
  name              = "/aws/elasticache/redis/${var.project_name}-${var.environment}"
  retention_in_days = 7

  tags = var.common_tags
}

# ===================================================================
# OUTPUTS
# ===================================================================

output "cluster_name" {
  description = "Name of the EKS cluster"
  value       = module.eks.cluster_name
}

output "cluster_endpoint" {
  description = "Endpoint for EKS control plane"
  value       = module.eks.cluster_endpoint
}

output "cluster_security_group_id" {
  description = "Security group ID attached to the EKS cluster"
  value       = module.eks.cluster_security_group_id
}

output "vpc_id" {
  description = "ID of the VPC"
  value       = module.vpc.vpc_id
}

output "private_subnets" {
  description = "List of IDs of private subnets"
  value       = module.vpc.private_subnets
}

output "public_subnets" {
  description = "List of IDs of public subnets"
  value       = module.vpc.public_subnets
}

output "rds_endpoint" {
  description = "RDS instance endpoint"
  value       = aws_db_instance.postgresql.endpoint
  sensitive   = true
}

output "redis_endpoint" {
  description = "Redis cluster endpoint"
  value       = aws_elasticache_replication_group.redis.primary_endpoint_address
  sensitive   = true
}

output "s3_buckets" {
  description = "S3 bucket names"
  value = {
    model_artifacts    = aws_s3_bucket.model_artifacts.bucket
    application_assets = aws_s3_bucket.application_assets.bucket
    security_logs     = aws_s3_bucket.security_logs.bucket
  }
}
