# 🏗️ Architecture INTEGRATION-HUB

Documentation technique détaillée de l'architecture du serveur central

---

## 📊 **Vue d'ensemble Architecture**

```mermaid
graph TB
    subgraph "Client Layer"
        WEB[Web Browser]
        API[API Clients]
        MOBILE[Mobile Apps]
    end

    subgraph "Load Balancer"
        NGINX[Nginx Reverse Proxy]
    end

    subgraph "Application Layer"
        subgraph "INTEGRATION-HUB (FastAPI)"
            MAIN[Main Server<br/>main.py]
            AUTH[Authentication<br/>JWT Middleware]
            RATE[Rate Limiting<br/>Redis Backend]
            LOG[Centralized Logging<br/>Structured JSON]
        end
    end

    subgraph "API Gateway"
        GATEWAY[API Router]
        FACE_API[Track A - FACE<br/>Financial Analysis]
        MAPAQ_API[Track B - MAPAQ<br/>Risk Prediction]
        INTEG_API[Track C - Integration<br/>Workflows]
    end

    subgraph "Business Logic"
        FACE_ENGINE[FACE Engine<br/>Cost Calculation]
        MAPAQ_MODEL[MAPAQ Model<br/>Risk Assessment]
        WORKFLOW[Integration<br/>Orchestrator]
    end

    subgraph "Data Layer"
        POSTGRES[(PostgreSQL<br/>Centralized DB)]
        REDIS[(Redis<br/>Cache & Sessions)]
        FILES[File Storage<br/>Exports & Logs]
    end

    subgraph "External Systems"
        TRACK_A[Track A - FACE<br/>Legacy System]
        TRACK_B[Track B - MAPAQ<br/>ML Pipeline]
        TRACK_C[Track C - INTEG<br/>Utilities]
    end

    WEB --> NGINX
    API --> NGINX
    MOBILE --> NGINX
    
    NGINX --> MAIN
    MAIN --> AUTH
    AUTH --> RATE
    RATE --> LOG
    LOG --> GATEWAY
    
    GATEWAY --> FACE_API
    GATEWAY --> MAPAQ_API
    GATEWAY --> INTEG_API
    
    FACE_API --> FACE_ENGINE
    MAPAQ_API --> MAPAQ_MODEL
    INTEG_API --> WORKFLOW
    
    FACE_ENGINE --> POSTGRES
    MAPAQ_MODEL --> POSTGRES
    WORKFLOW --> POSTGRES
    
    MAIN --> REDIS
    RATE --> REDIS
    
    FACE_ENGINE -.-> TRACK_A
    MAPAQ_MODEL -.-> TRACK_B
    WORKFLOW -.-> TRACK_C
    
    LOG --> FILES
```

---

## 🔧 **Composants Détaillés**

### **1. Serveur Principal (main.py)**

```python
# Architecture du serveur principal
FastAPI Application
├── Configuration centralisée (config.py)
├── Logging structuré (logging_config.py)
├── Middleware Stack
│   ├── TrustedHostMiddleware (sécurité)
│   ├── CORSMiddleware (cross-origin)
│   ├── RateLimitMiddleware (limitation requêtes)
│   └── LoggingMiddleware (audit trail)
├── Authentication System (JWT)
├── API Routes
│   ├── /auth/* (authentification)
│   ├── /api/v1/face/* (Track A)
│   ├── /api/v1/mapaq/* (Track B)
│   ├── /api/v1/integration/* (Track C)
│   └── /admin/* (administration)
└── Error Handlers
```

**Caractéristiques** :
- ✅ Configuration 0.0.0.0 pour IP publique
- ✅ Support SSL/TLS
- ✅ Multi-workers en production
- ✅ Health checks intégrés
- ✅ Métriques de performance

### **2. Système d'Authentification**

```mermaid
sequenceDiagram
    participant Client
    participant API
    participant Auth
    participant JWT
    participant DB

    Client->>API: POST /auth/login
    API->>Auth: Validate credentials
    Auth->>DB: Check user
    DB-->>Auth: User data
    Auth->>JWT: Generate tokens
    JWT-->>Auth: Access + Refresh tokens
    Auth-->>API: Token response
    API-->>Client: JWT tokens

    Note over Client: Store tokens securely

    Client->>API: GET /api/v1/face/simulate
    API->>Auth: Validate Bearer token
    Auth->>JWT: Decode & verify
    JWT-->>Auth: Token data
    Auth-->>API: User context
    API->>API: Process request
    API-->>Client: Response + new headers
```

**Fonctionnalités** :
- ✅ JWT avec expiration configurable
- ✅ Refresh tokens pour renouvellement
- ✅ Rôles utilisateur (user/admin)
- ✅ Logs de sécurité détaillés
- ✅ Protection contre les attaques brute force

### **3. Rate Limiting**

```mermaid
graph LR
    subgraph "Rate Limiting Flow"
        REQ[Incoming Request]
        IP[Extract Client IP]
        REDIS{Redis Available?}
        MEM[Memory Storage]
        CHECK[Check Limits]
        ALLOW[Allow Request]
        BLOCK[Block Request<br/>429 Status]
    end

    REQ --> IP
    IP --> REDIS
    REDIS -->|Yes| CHECK
    REDIS -->|No| MEM
    MEM --> CHECK
    CHECK -->|Under Limit| ALLOW
    CHECK -->|Over Limit| BLOCK
```

**Configuration** :
- **Fenêtre** : 60 secondes par défaut
- **Limite** : 100 requêtes/fenêtre
- **Burst** : 20 requêtes/10 secondes
- **Backend** : Redis (fallback mémoire)
- **Exemptions** : Health checks, documentation

### **4. Base de Données Centralisée**

```sql
-- Schéma unifié PostgreSQL
┌─────────────────────────────────────────┐
│              INTEGRATION-HUB            │
│            PostgreSQL Schema            │
└─────────────────────────────────────────┘

┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   COMMON TABLES │  │   TRACK A TABLES│  │   TRACK B TABLES│
├─────────────────┤  ├─────────────────┤  ├─────────────────┤
│ users           │  │ face_themes     │  │ mapaq_restaurants│
│ user_sessions   │  │ face_simulations│  │ mapaq_inspections│
│ audit_logs      │  │ face_cost_factors│ │ mapaq_violations │
│ system_metrics  │  │ face_sim_details│  │ mapaq_predictions│
└─────────────────┘  └─────────────────┘  └─────────────────┘

┌─────────────────┐  ┌─────────────────┐
│ INTEGRATION     │  │   MONITORING    │
├─────────────────┤  ├─────────────────┤
│ workflows       │  │ system_metrics  │
│ batch_tasks     │  │ audit_logs      │
│ combined_views  │  │ error_logs      │
└─────────────────┘  └─────────────────┘
```

**Migration SQLite → PostgreSQL** :
- ✅ Schéma unifié pour tous les tracks
- ✅ Scripts de migration automatisés
- ✅ Indexes optimisés pour performance
- ✅ Contraintes d'intégrité référentielle
- ✅ Vues combinées pour analyses cross-track

### **5. Logging Centralisé**

```mermaid
graph TD
    subgraph "Log Sources"
        APP[Application Logs]
        HTTP[HTTP Requests]
        SEC[Security Events]
        DB[Database Operations]
        SYS[System Metrics]
    end

    subgraph "Log Processing"
        FORMATTER[JSON Formatter]
        ROUTER[Log Router]
    end

    subgraph "Log Destinations"
        CONSOLE[Console Output<br/>Colored]
        MAIN[Main Log File<br/>Rotating]
        ERROR[Error Log<br/>Separate]
        ACCESS[Access Log<br/>HTTP Only]
        SECURITY[Security Log<br/>Audit Trail]
    end

    APP --> FORMATTER
    HTTP --> FORMATTER
    SEC --> FORMATTER
    DB --> FORMATTER
    SYS --> FORMATTER

    FORMATTER --> ROUTER

    ROUTER --> CONSOLE
    ROUTER --> MAIN
    ROUTER --> ERROR
    ROUTER --> ACCESS
    ROUTER --> SECURITY
```

**Structure des logs JSON** :
```json
{
  "timestamp": "2025-09-25T20:53:16.433561",
  "level": "INFO",
  "logger": "main",
  "message": "Request completed",
  "module": "main",
  "function": "logging_middleware",
  "line": 75,
  "user_id": "admin-001",
  "request_id": "req-12345",
  "ip_address": "192.168.1.100",
  "method": "GET",
  "endpoint": "/api/v1/face/simulate",
  "status_code": 200,
  "response_time": 0.045
}
```

---

## 🔄 **Flux de Données**

### **1. Flux d'Authentification**

```mermaid
sequenceDiagram
    participant U as User
    participant W as Web Interface
    participant A as API Gateway
    participant Auth as Auth Service
    participant DB as Database
    participant L as Logger

    U->>W: Login Form
    W->>A: POST /auth/login
    A->>Auth: Validate credentials
    Auth->>DB: Query user
    DB-->>Auth: User data
    Auth->>L: Log login attempt
    Auth-->>A: JWT tokens
    A-->>W: Token response
    W->>W: Store tokens
    W-->>U: Dashboard access

    Note over U,L: Subsequent requests use Bearer token
```

### **2. Flux de Simulation FACE**

```mermaid
sequenceDiagram
    participant C as Client
    participant G as API Gateway
    participant F as FACE Service
    participant DB as Database
    participant E as FACE Engine
    participant L as Logger

    C->>G: GET /api/v1/face/simulate
    G->>G: Validate JWT token
    G->>F: Route to FACE service
    F->>L: Log simulation request
    F->>DB: Get cost factors
    DB-->>F: Cost data
    F->>E: Calculate costs
    E-->>F: Results
    F->>DB: Store simulation
    F->>L: Log completion
    F-->>G: Simulation results
    G-->>C: JSON response
```

### **3. Flux de Prédiction MAPAQ**

```mermaid
sequenceDiagram
    participant C as Client
    participant G as API Gateway
    participant M as MAPAQ Service
    participant DB as Database
    participant ML as ML Model
    participant L as Logger

    C->>G: GET /api/v1/mapaq/predict
    G->>G: Validate JWT token
    G->>M: Route to MAPAQ service
    M->>L: Log prediction request
    M->>DB: Get restaurant data
    DB-->>M: Historical data
    M->>ML: Run prediction model
    ML-->>M: Risk assessment
    M->>DB: Store prediction
    M->>L: Log completion
    M-->>G: Prediction results
    G-->>C: JSON response
```

---

## 🛡️ **Sécurité Architecture**

### **1. Couches de Sécurité**

```mermaid
graph TB
    subgraph "Security Layers"
        L1[Layer 1: Network<br/>Firewall, IP Filtering]
        L2[Layer 2: Transport<br/>SSL/TLS, HTTPS]
        L3[Layer 3: Application<br/>CORS, Trusted Hosts]
        L4[Layer 4: Authentication<br/>JWT, Role-based]
        L5[Layer 5: Authorization<br/>Endpoint Protection]
        L6[Layer 6: Rate Limiting<br/>DoS Protection]
        L7[Layer 7: Logging<br/>Audit Trail]
    end

    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L6
    L6 --> L7
```

### **2. Matrice d'Autorisation**

| Endpoint | Public | User | Admin |
|----------|--------|------|-------|
| `/` | ✅ | ✅ | ✅ |
| `/health` | ✅ | ✅ | ✅ |
| `/docs` | ✅ | ✅ | ✅ |
| `/auth/login` | ✅ | ✅ | ✅ |
| `/auth/me` | ❌ | ✅ | ✅ |
| `/api/v1/face/simulate` | ❌ | ✅ | ✅ |
| `/api/v1/mapaq/predict` | ❌ | ✅ | ✅ |
| `/api/v1/integration/workflow` | ❌ | ✅ | ✅ |
| `/admin/stats` | ❌ | ❌ | ✅ |
| `/admin/infrastructure-tests` | ❌ | ❌ | ✅ |

---

## 📈 **Performance Architecture**

### **1. Optimisations**

```mermaid
graph LR
    subgraph "Performance Optimizations"
        POOL[Connection Pooling<br/>PostgreSQL]
        CACHE[Redis Caching<br/>Session & Rate Limits]
        ASYNC[Async Processing<br/>FastAPI + uvicorn]
        WORKER[Multi-Worker<br/>Production Mode]
        COMPRESS[Response Compression<br/>Gzip]
        STATIC[Static File Serving<br/>Nginx]
    end

    subgraph "Monitoring"
        METRICS[Response Time Metrics]
        HEALTH[Health Checks]
        ALERTS[Performance Alerts]
    end

    POOL --> METRICS
    CACHE --> METRICS
    ASYNC --> METRICS
    WORKER --> METRICS
    
    METRICS --> HEALTH
    HEALTH --> ALERTS
```

### **2. Métriques Clés**

| Métrique | Cible | Critique |
|----------|-------|----------|
| Temps de réponse API | < 100ms | < 500ms |
| Requêtes/seconde | 100+ | 50+ |
| Utilisation CPU | < 70% | < 90% |
| Utilisation RAM | < 80% | < 95% |
| Connexions DB | < 80% pool | < 95% pool |
| Taux d'erreur | < 1% | < 5% |

---

## 🔄 **Intégration avec les Tracks**

### **1. Track A - FACE Integration**

```mermaid
graph LR
    subgraph "INTEGRATION-HUB"
        API_FACE[FACE API Endpoints]
        FACE_SERVICE[FACE Service Layer]
    end

    subgraph "Track A - FACE"
        ENGINE[engine.py]
        CLASSES[engine_classes.py]
        DATA[SQLite Database]
    end

    subgraph "Centralized Storage"
        POSTGRES[PostgreSQL]
        SCHEMA[Unified Schema]
    end

    API_FACE --> FACE_SERVICE
    FACE_SERVICE -.-> ENGINE
    FACE_SERVICE -.-> CLASSES
    FACE_SERVICE --> POSTGRES
    
    DATA -.-> POSTGRES
    POSTGRES --> SCHEMA
```

**Points d'intégration** :
- ✅ Migration SQLite → PostgreSQL
- ✅ API wrapping des fonctions de calcul
- ✅ Standardisation des paramètres d'entrée
- ✅ Logging unifié des opérations

### **2. Track B - MAPAQ Integration**

```mermaid
graph LR
    subgraph "INTEGRATION-HUB"
        API_MAPAQ[MAPAQ API Endpoints]
        MAPAQ_SERVICE[MAPAQ Service Layer]
    end

    subgraph "Track B - MAPAQ"
        MODEL[ML Models]
        DASHBOARD[Dashboard Components]
        PIPELINE[Data Pipeline]
    end

    subgraph "Centralized Storage"
        POSTGRES[PostgreSQL]
        PREDICTIONS[Prediction Storage]
    end

    API_MAPAQ --> MAPAQ_SERVICE
    MAPAQ_SERVICE -.-> MODEL
    MAPAQ_SERVICE -.-> PIPELINE
    MAPAQ_SERVICE --> POSTGRES
    
    PREDICTIONS --> POSTGRES
```

**Points d'intégration** :
- ✅ Exposition des modèles ML via API
- ✅ Centralisation des données de prédiction
- ✅ Intégration du pipeline de données
- ✅ Métriques de performance des modèles

### **3. Track C - Integration Services**

```mermaid
graph LR
    subgraph "INTEGRATION-HUB"
        WORKFLOW[Workflow Engine]
        ORCHESTRATOR[Service Orchestrator]
    end

    subgraph "Track C - INTEG"
        UTILS[Utility Functions]
        COMPONENTS[Shared Components]
        SERVICES[Integration Services]
    end

    subgraph "Cross-Track Operations"
        COMBINED[Combined Analysis]
        REPORTS[Unified Reports]
        BATCH[Batch Processing]
    end

    WORKFLOW --> ORCHESTRATOR
    ORCHESTRATOR -.-> UTILS
    ORCHESTRATOR -.-> SERVICES
    ORCHESTRATOR --> COMBINED
    
    COMBINED --> REPORTS
    COMBINED --> BATCH
```

**Points d'intégration** :
- ✅ Orchestration des workflows cross-track
- ✅ Composants partagés réutilisables
- ✅ Traitement batch unifié
- ✅ Génération de rapports combinés

---

## 🚀 **Évolutivité**

### **1. Architecture Microservices (Future)**

```mermaid
graph TB
    subgraph "API Gateway Layer"
        GATEWAY[Integration Hub Gateway]
    end

    subgraph "Microservices"
        AUTH_MS[Auth Service]
        FACE_MS[FACE Service]
        MAPAQ_MS[MAPAQ Service]
        WORKFLOW_MS[Workflow Service]
        NOTIFICATION_MS[Notification Service]
    end

    subgraph "Data Layer"
        AUTH_DB[(Auth DB)]
        FACE_DB[(FACE DB)]
        MAPAQ_DB[(MAPAQ DB)]
        SHARED_DB[(Shared DB)]
    end

    subgraph "Infrastructure"
        REDIS_CLUSTER[(Redis Cluster)]
        MESSAGE_QUEUE[Message Queue]
        FILE_STORAGE[File Storage]
    end

    GATEWAY --> AUTH_MS
    GATEWAY --> FACE_MS
    GATEWAY --> MAPAQ_MS
    GATEWAY --> WORKFLOW_MS

    AUTH_MS --> AUTH_DB
    FACE_MS --> FACE_DB
    MAPAQ_MS --> MAPAQ_DB
    WORKFLOW_MS --> SHARED_DB

    AUTH_MS --> REDIS_CLUSTER
    FACE_MS --> MESSAGE_QUEUE
    MAPAQ_MS --> MESSAGE_QUEUE
    WORKFLOW_MS --> FILE_STORAGE
```

### **2. Stratégie de Scaling**

| Composant | Scaling Horizontal | Scaling Vertical |
|-----------|-------------------|------------------|
| FastAPI App | ✅ Multi-instances | ✅ Plus de CPU/RAM |
| PostgreSQL | ✅ Read Replicas | ✅ Plus de ressources |
| Redis | ✅ Cluster Mode | ✅ Plus de mémoire |
| Nginx | ✅ Load Balancer | ✅ Plus de connexions |

---

## 📊 **Diagrammes de Déploiement**

### **1. Déploiement Simple (Développement)**

```mermaid
graph TB
    subgraph "Single Server"
        subgraph "Docker Containers"
            APP[Integration Hub<br/>FastAPI]
            DB[PostgreSQL<br/>Database]
            CACHE[Redis<br/>Cache]
        end
        
        subgraph "Host System"
            NGINX[Nginx<br/>Reverse Proxy]
            FILES[File System<br/>Logs & Exports]
        end
    end

    NGINX --> APP
    APP --> DB
    APP --> CACHE
    APP --> FILES
```

### **2. Déploiement Production (High Availability)**

```mermaid
graph TB
    subgraph "Load Balancer Tier"
        LB[Load Balancer<br/>Nginx/HAProxy]
    end

    subgraph "Application Tier"
        APP1[Integration Hub 1]
        APP2[Integration Hub 2]
        APP3[Integration Hub 3]
    end

    subgraph "Database Tier"
        DB_MASTER[(PostgreSQL<br/>Master)]
        DB_REPLICA1[(PostgreSQL<br/>Replica 1)]
        DB_REPLICA2[(PostgreSQL<br/>Replica 2)]
    end

    subgraph "Cache Tier"
        REDIS_MASTER[(Redis Master)]
        REDIS_REPLICA[(Redis Replica)]
    end

    subgraph "Storage Tier"
        NFS[Shared Storage<br/>NFS/S3]
    end

    LB --> APP1
    LB --> APP2
    LB --> APP3

    APP1 --> DB_MASTER
    APP2 --> DB_MASTER
    APP3 --> DB_MASTER

    APP1 --> DB_REPLICA1
    APP2 --> DB_REPLICA2
    APP3 --> DB_REPLICA1

    APP1 --> REDIS_MASTER
    APP2 --> REDIS_MASTER
    APP3 --> REDIS_MASTER

    REDIS_MASTER --> REDIS_REPLICA

    APP1 --> NFS
    APP2 --> NFS
    APP3 --> NFS
```

---

*Documentation Architecture INTEGRATION-HUB v1.0.0*
