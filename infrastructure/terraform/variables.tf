# ===================================================================
# TERRAFORM VARIABLES FOR SECURE CHAT AI CI/CD PIPELINE
# Supporting all specified technologies and three-silo architecture
# ===================================================================

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "secure-chat-ai"
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "dev"
  validation {
    condition     = contains(["dev", "staging", "prod"], var.environment)
    error_message = "Environment must be dev, staging, or prod."
  }
}

variable "aws_region" {
  description = "AWS region"
  type        = string
  default     = "us-west-2"
}

# ===================================================================
# NETWORKING VARIABLES
# ===================================================================

variable "vpc_cidr" {
  description = "CIDR block for VPC"
  type        = string
  default     = "10.0.0.0/16"
}

variable "private_subnets" {
  description = "Private subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
}

variable "public_subnets" {
  description = "Public subnet CIDR blocks"
  type        = list(string)
  default     = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]
}

# Three-Silo Architecture CIDR blocks
variable "development_silo_cidr" {
  description = "CIDR block for development silo"
  type        = string
  default     = "10.0.10.0/24"
}

variable "delivery_silo_cidr" {
  description = "CIDR block for delivery silo"
  type        = string
  default     = "10.0.20.0/24"
}

variable "security_silo_cidr" {
  description = "CIDR block for security silo"
  type        = string
  default     = "10.0.30.0/24"
}

# ===================================================================
# KUBERNETES VARIABLES
# ===================================================================

variable "kubernetes_version" {
  description = "Kubernetes version"
  type        = string
  default     = "1.28"
}

variable "node_instance_types" {
  description = "EC2 instance types for different silos"
  type = object({
    development = list(string)  # GPU instances for PyTorch, TensorFlow, JAX
    delivery    = list(string)  # High-performance for FastAPI, Flask, Triton
    security    = list(string)  # Monitoring and compliance
  })
  default = {
    development = ["g4dn.xlarge", "g4dn.2xlarge", "g4dn.4xlarge"]  # GPU for ML training
    delivery    = ["c5.large", "c5.xlarge", "c5.2xlarge", "c5.4xlarge"]  # CPU for serving
    security    = ["m5.large", "m5.xlarge"]  # General purpose for monitoring
  }
}

# ===================================================================
# MODEL TRAINING INFRASTRUCTURE VARIABLES
# ===================================================================

variable "pytorch_distributed_config" {
  description = "PyTorch distributed training configuration"
  type = object({
    master_port    = number
    world_size     = number
    backend        = string
    enable_deepspeed = bool
  })
  default = {
    master_port    = 29500
    world_size     = 4
    backend        = "nccl"
    enable_deepspeed = true
  }
}

variable "tensorflow_config" {
  description = "TensorFlow training configuration"
  type = object({
    enable_mixed_precision = bool
    enable_xla            = bool
    distribution_strategy = string
  })
  default = {
    enable_mixed_precision = true
    enable_xla            = true
    distribution_strategy = "MultiWorkerMirroredStrategy"
  }
}

variable "jax_config" {
  description = "JAX configuration for advanced ML"
  type = object({
    enable_jit     = bool
    backend        = string
    memory_fraction = number
  })
  default = {
    enable_jit     = true
    backend        = "gpu"
    memory_fraction = 0.8
  }
}

# ===================================================================
# DATA PROCESSING VARIABLES
# ===================================================================

variable "spark_config" {
  description = "Apache Spark configuration for data processing"
  type = object({
    executor_instances = number
    executor_cores     = number
    executor_memory    = string
    driver_memory      = string
  })
  default = {
    executor_instances = 4
    executor_cores     = 2
    executor_memory    = "4g"
    driver_memory      = "2g"
  }
}

variable "dask_config" {
  description = "Dask configuration for distributed computing"
  type = object({
    scheduler_replicas = number
    worker_replicas    = number
    worker_resources   = map(string)
  })
  default = {
    scheduler_replicas = 1
    worker_replicas    = 4
    worker_resources = {
      memory = "4Gi"
      cpu    = "2"
    }
  }
}

# ===================================================================
# MODEL SERVING VARIABLES
# ===================================================================

variable "fastapi_config" {
  description = "FastAPI serving configuration"
  type = object({
    replicas    = number
    resources   = map(string)
    autoscaling = object({
      min_replicas = number
      max_replicas = number
      cpu_threshold = number
    })
  })
  default = {
    replicas = 3
    resources = {
      memory = "2Gi"
      cpu    = "1"
    }
    autoscaling = {
      min_replicas = 2
      max_replicas = 10
      cpu_threshold = 70
    }
  }
}

variable "triton_config" {
  description = "NVIDIA Triton Inference Server configuration"
  type = object({
    replicas        = number
    model_repository = string
    enable_gpu      = bool
    gpu_memory      = string
  })
  default = {
    replicas        = 2
    model_repository = "s3://secure-chat-ai-model-artifacts/triton-models"
    enable_gpu      = true
    gpu_memory      = "8Gi"
  }
}

# ===================================================================
# DATABASE VARIABLES
# ===================================================================

variable "db_instance_class" {
  description = "RDS instance class"
  type        = string
  default     = "db.r6g.large"
}

variable "db_name" {
  description = "Database name"
  type        = string
  default     = "securechatai"
}

variable "db_username" {
  description = "Database username"
  type        = string
  default     = "postgres"
}

variable "db_password" {
  description = "Database password"
  type        = string
  sensitive   = true
  default     = ""
}

# ===================================================================
# REDIS VARIABLES
# ===================================================================

variable "redis_node_type" {
  description = "ElastiCache Redis node type"
  type        = string
  default     = "cache.r6g.large"
}

variable "redis_auth_token" {
  description = "Redis authentication token"
  type        = string
  sensitive   = true
  default     = ""
}

# ===================================================================
# VECTOR DATABASE VARIABLES (PINECONE, FAISS)
# ===================================================================

variable "vector_db_config" {
  description = "Vector database configuration for memory/context"
  type = object({
    provider    = string  # "pinecone" or "faiss"
    dimension   = number
    metric      = string
    replicas    = number
    shards      = number
  })
  default = {
    provider  = "faiss"
    dimension = 768
    metric    = "cosine"
    replicas  = 2
    shards    = 4
  }
}

variable "pinecone_config" {
  description = "Pinecone vector database configuration"
  type = object({
    environment = string
    api_key     = string
    index_name  = string
  })
  default = {
    environment = "us-west1-gcp"
    api_key     = ""
    index_name  = "secure-chat-memory"
  }
  sensitive = true
}

# ===================================================================
# FRONTEND VARIABLES (REACT, NEXT.JS, TAILWIND)
# ===================================================================

variable "frontend_config" {
  description = "Frontend application configuration"
  type = object({
    framework     = string  # "react" or "nextjs"
    build_command = string
    output_dir    = string
    env_vars      = map(string)
  })
  default = {
    framework     = "nextjs"
    build_command = "npm run build"
    output_dir    = "dist"
    env_vars = {
      NODE_ENV = "production"
      NEXT_TELEMETRY_DISABLED = "1"
    }
  }
}

variable "cdn_config" {
  description = "CDN configuration for frontend assets"
  type = object({
    enable_cloudfront = bool
    cache_policy      = string
    compress          = bool
  })
  default = {
    enable_cloudfront = true
    cache_policy      = "CachingOptimized"
    compress          = true
  }
}

# ===================================================================
# FINE-TUNING VARIABLES (LORA, QLORA, PEFT, RLHF)
# ===================================================================

variable "fine_tuning_config" {
  description = "Model fine-tuning configuration"
  type = object({
    enable_lora    = bool
    enable_qlora   = bool
    enable_peft    = bool
    enable_rlhf    = bool
    lora_rank      = number
    lora_alpha     = number
    target_modules = list(string)
  })
  default = {
    enable_lora    = true
    enable_qlora   = true
    enable_peft    = true
    enable_rlhf    = false  # Requires specialized setup
    lora_rank      = 16
    lora_alpha     = 32
    target_modules = ["q_proj", "v_proj", "k_proj", "o_proj"]
  }
}

variable "huggingface_config" {
  description = "Hugging Face Transformers configuration"
  type = object({
    model_hub_cache_dir = string
    enable_model_cards  = bool
    push_to_hub        = bool
    hub_token          = string
  })
  default = {
    model_hub_cache_dir = "/opt/ml/model-cache"
    enable_model_cards  = true
    push_to_hub        = false
    hub_token          = ""
  }
  sensitive = true
}

# ===================================================================
# CI/CD VARIABLES
# ===================================================================

variable "jenkins_config" {
  description = "Jenkins CI configuration"
  type = object({
    enable_jenkins     = bool
    admin_password     = string
    plugins           = list(string)
    executor_count    = number
    enable_blue_ocean = bool
  })
  default = {
    enable_jenkins     = true
    admin_password     = ""
    executor_count     = 4
    enable_blue_ocean = true
    plugins = [
      "kubernetes",
      "docker-workflow",
      "pipeline-stage-view",
      "blueocean",
      "github",
      "slack",
      "junit"
    ]
  }
  sensitive = true
}

variable "docker_registry_config" {
  description = "Docker registry configuration"
  type = object({
    registry_url    = string
    enable_scanning = bool
    retention_days  = number
  })
  default = {
    registry_url    = ""  # Will use ECR
    enable_scanning = true
    retention_days  = 30
  }
}

# ===================================================================
# MONITORING AND LOGGING VARIABLES
# ===================================================================

variable "monitoring_config" {
  description = "Monitoring stack configuration"
  type = object({
    enable_prometheus   = bool
    enable_grafana     = bool
    enable_alertmanager = bool
    enable_elasticsearch = bool
    enable_kibana      = bool
    enable_fluent_bit  = bool
    retention_days     = number
  })
  default = {
    enable_prometheus   = true
    enable_grafana     = true
    enable_alertmanager = true
    enable_elasticsearch = true
    enable_kibana      = true
    enable_fluent_bit  = true
    retention_days     = 30
  }
}

variable "security_scanning_config" {
  description = "Security scanning and compliance configuration"
  type = object({
    enable_vault       = bool
    enable_falco       = bool
    enable_opa         = bool
    enable_twistlock   = bool
    compliance_framework = string
  })
  default = {
    enable_vault       = true
    enable_falco       = true
    enable_opa         = true
    enable_twistlock   = false
    compliance_framework = "SOC2"
  }
}

# ===================================================================
# MULTI-CLOUD VARIABLES
# ===================================================================

variable "multi_cloud_config" {
  description = "Multi-cloud deployment configuration"
  type = object({
    enable_gcp   = bool
    enable_azure = bool
    primary_cloud = string
  })
  default = {
    enable_gcp   = false
    enable_azure = false
    primary_cloud = "aws"
  }
}

variable "gcp_config" {
  description = "Google Cloud Platform configuration"
  type = object({
    project_id = string
    region     = string
    zone       = string
  })
  default = {
    project_id = ""
    region     = "us-west1"
    zone       = "us-west1-a"
  }
}

variable "azure_config" {
  description = "Azure configuration"
  type = object({
    subscription_id     = string
    resource_group_name = string
    location           = string
  })
  default = {
    subscription_id     = ""
    resource_group_name = ""
    location           = "West US 2"
  }
}

# ===================================================================
# COMMON TAGS
# ===================================================================

variable "common_tags" {
  description = "Common tags to be applied to all resources"
  type        = map(string)
  default = {
    Project     = "secure-chat-ai"
    Environment = "dev"
    ManagedBy   = "terraform"
    Owner       = "devops-team"
    CostCenter  = "engineering"
    Compliance  = "SOC2"
  }
} 