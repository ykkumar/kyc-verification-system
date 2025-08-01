# 🗄️ KYC VERIFICATION SYSTEM - DATABASE SCHEMA

## 📊 Database Overview

The KYC Verification System uses **SQLite** database with 6 core tables designed for comprehensive identity verification, fraud detection, and audit tracking.

### 🏗️ Database Architecture

```
📦 enhanced_kyc.db (SQLite Database)
├── 📋 kyc_records              (Primary table - All verification records)
├── 🚨 fraud_detection_logs     (Fraud analysis and detection results)
├── 📄 document_analysis        (Document verification and OCR results)
├── 👤 biometric_analysis       (Biometric verification and liveness detection)
├── ⚡ performance_monitoring   (System performance metrics)
└── 📝 system_audit_logs        (Complete system audit trail)
```

---

## 📋 1. KYC_RECORDS (Primary Table)

**Purpose:** Central table storing all KYC verification records

| Column | Type | Description | Key |
|--------|------|-------------|-----|
| `id` | INTEGER | Auto-incrementing primary key | PK |
| `verification_id` | TEXT | Unique verification identifier (UUID) | UK |
| `session_id` | TEXT | Web session identifier | |
| `full_name` | TEXT | Customer's full name | |
| `email` | TEXT | Customer's email address | INDEXED |
| `phone` | TEXT | Customer's phone number | INDEXED |
| `decision` | TEXT | Final verification decision (APPROVED/REJECTED/PENDING) | |
| `confidence` | REAL | Confidence score (0.0-1.0) | |
| `overall_score` | REAL | Overall verification score (0-100) | |
| `reason` | TEXT | Decision reasoning | |
| `processing_time_ms` | REAL | Total processing time in milliseconds | |
| `created_at` | TEXT | Record creation timestamp | INDEXED |
| `updated_at` | TEXT | Last update timestamp | |
| `ip_address` | TEXT | Client IP address | |
| `user_agent` | TEXT | Client browser/device information | |
| `documents_uploaded` | INTEGER | Number of documents uploaded | |
| `biometric_captured` | BOOLEAN | Whether biometric data was captured | |
| `risk_level` | TEXT | Risk assessment (low/medium/high) | |
| `fraud_indicators` | TEXT | JSON array of fraud indicators | |
| `verification_steps_completed` | TEXT | JSON array of completed steps | |
| `documents_metadata` | TEXT | JSON metadata of uploaded documents | |
| `biometric_data` | TEXT | JSON biometric analysis results | |
| `analysis_results` | TEXT | JSON comprehensive analysis results | |
| `masked_data_applied` | BOOLEAN | Whether data masking was applied | |
| `status` | TEXT | Current status (completed/in_progress/failed) | |

### 🔗 Relationships
- **One-to-Many** with all other tables via `verification_id`

---

## 🚨 2. FRAUD_DETECTION_LOGS

**Purpose:** Track fraud detection results and analysis

| Column | Type | Description | Key |
|--------|------|-------------|-----|
| `id` | INTEGER | Auto-incrementing primary key | PK |
| `verification_id` | TEXT | Links to kyc_records | FK |
| `fraud_type` | TEXT | Type of fraud detected | |
| `severity` | TEXT | Fraud severity level (low/medium/high/critical) | INDEXED |
| `description` | TEXT | Detailed fraud description | |
| `detected_at` | TEXT | Timestamp when fraud was detected | INDEXED |
| `fraud_score` | REAL | Fraud probability score (0.0-1.0) | |
| `detection_method` | TEXT | Method used for detection | |
| `raw_data` | TEXT | JSON raw detection data | |
| `action_taken` | TEXT | Action taken based on detection | |
| `false_positive` | BOOLEAN | Whether this was a false positive | |
| `reviewed_by` | TEXT | Reviewer identifier | |
| `reviewed_at` | TEXT | Review timestamp | |
| `review_notes` | TEXT | Review notes and comments | |

### 🔗 Relationships
- **Many-to-One** with `kyc_records` via `verification_id`

---

## 📄 3. DOCUMENT_ANALYSIS

**Purpose:** Store document verification and OCR analysis results

| Column | Type | Description | Key |
|--------|------|-------------|-----|
| `id` | INTEGER | Auto-incrementing primary key | PK |
| `verification_id` | TEXT | Links to kyc_records | FK |
| `document_type` | TEXT | Type of document (passport/license/id_card) | |
| `filename` | TEXT | Original filename | |
| `file_size` | INTEGER | File size in bytes | |
| `file_hash` | TEXT | SHA-256 hash of the file | |
| `upload_timestamp` | TEXT | When document was uploaded | |
| `authenticity_score` | REAL | Document authenticity score (0.0-1.0) | |
| `quality_score` | REAL | Image quality score (0.0-1.0) | |
| `tampering_detected` | BOOLEAN | Whether tampering was detected | |
| `fraud_indicators` | TEXT | JSON array of document fraud indicators | |
| `extracted_data` | TEXT | JSON OCR extracted data | |
| `analysis_metadata` | TEXT | JSON analysis metadata | |

### 🔗 Relationships
- **Many-to-One** with `kyc_records` via `verification_id`

---

## 👤 4. BIOMETRIC_ANALYSIS

**Purpose:** Store biometric verification and liveness detection results

| Column | Type | Description | Key |
|--------|------|-------------|-----|
| `id` | INTEGER | Auto-incrementing primary key | PK |
| `verification_id` | TEXT | Links to kyc_records | FK |
| `biometric_type` | TEXT | Type of biometric (selfie/video/fingerprint) | |
| `capture_timestamp` | TEXT | When biometric was captured | |
| `liveness_score` | REAL | Liveness detection score (0.0-1.0) | |
| `quality_score` | REAL | Biometric quality score (0.0-1.0) | |
| `authenticity_score` | REAL | Authenticity score (0.0-1.0) | |
| `spoof_detected` | BOOLEAN | Whether spoofing was detected | |
| `face_match_score` | REAL | Face matching score vs document photo | |
| `biometric_hash` | TEXT | Hashed biometric template | |
| `analysis_metadata` | TEXT | JSON analysis metadata | |

### 🔗 Relationships
- **Many-to-One** with `kyc_records` via `verification_id`

---

## ⚡ 5. PERFORMANCE_MONITORING

**Purpose:** Track system performance metrics for each verification

| Column | Type | Description | Key |
|--------|------|-------------|-----|
| `id` | INTEGER | Auto-incrementing primary key | PK |
| `verification_id` | TEXT | Links to kyc_records | FK |
| `operation_type` | TEXT | Type of operation being monitored | |
| `start_time` | TEXT | Operation start timestamp | |
| `end_time` | TEXT | Operation end timestamp | |
| `duration_ms` | REAL | Operation duration in milliseconds | |
| `cpu_usage` | REAL | CPU usage percentage | |
| `memory_usage` | REAL | Memory usage in MB | |
| `success` | BOOLEAN | Whether operation succeeded | |
| `error_message` | TEXT | Error message if operation failed | |

### 🔗 Relationships
- **Many-to-One** with `kyc_records` via `verification_id`

---

## 📝 6. SYSTEM_AUDIT_LOGS

**Purpose:** Comprehensive audit trail of all system activities

| Column | Type | Description | Key |
|--------|------|-------------|-----|
| `id` | INTEGER | Auto-incrementing primary key | PK |
| `event_type` | TEXT | Type of event | INDEXED |
| `event_category` | TEXT | Event category | |
| `event_description` | TEXT | Detailed event description | |
| `verification_id` | TEXT | Optional link to kyc_records | |
| `user_identifier` | TEXT | User/system identifier | |
| `timestamp` | TEXT | Event timestamp | INDEXED |
| `event_data` | TEXT | JSON event data | |
| `severity` | TEXT | Event severity (info/warning/error/critical) | |
| `source_ip` | TEXT | Source IP address | |
| `user_agent` | TEXT | User agent string | |
| `session_id` | TEXT | Session identifier | |

### 🔗 Relationships
- **Many-to-One** with `kyc_records` via `verification_id` (optional)

---

## 🔗 Database Relationships Hierarchy

```
kyc_records (1)
    ├── fraud_detection_logs (Many)
    ├── document_analysis (Many)
    ├── biometric_analysis (Many)
    ├── performance_monitoring (Many)
    └── system_audit_logs (Many) [Optional relationship]
```

## 📊 Data Flow Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Input    │───▶│   KYC_RECORDS    │◀───│  All Child      │
│                 │    │  (Primary Hub)   │    │  Tables         │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                    ┌───────────┼───────────┐
                    ▼           ▼           ▼
            ┌───────────┐ ┌──────────┐ ┌─────────────┐
            │  Document │ │Biometric │ │   Fraud     │
            │ Analysis  │ │Analysis  │ │ Detection   │
            └───────────┘ └──────────┘ └─────────────┘
                    │           │           │
                    └───────────┼───────────┘
                                ▼
                    ┌─────────────────────────┐
                    │   System Audit Logs     │
                    │ (Complete Activity Log) │
                    └─────────────────────────┘
```

## 🔍 Key Database Features

### 🚀 Performance Optimizations
- **Indexes** on frequently queried columns
- **Foreign key constraints** for data integrity
- **JSON storage** for flexible metadata

### 🔒 Security Features
- **Hashed biometric data** for privacy
- **File hash verification** for document integrity
- **IP address logging** for audit trails

### 📈 Analytics Capabilities
- **Comprehensive fraud scoring**
- **Performance monitoring** with metrics
- **Complete audit trail** for compliance

### 🛡️ Data Integrity
- **UNIQUE constraints** on verification IDs
- **Foreign key relationships** between tables
- **Boolean flags** for status tracking

---

## 📊 Database Statistics

| Metric | Current Value |
|--------|---------------|
| **Total Tables** | 6 |
| **Total Indexes** | 11 |
| **Foreign Key Relationships** | 5 |
| **JSON Storage Fields** | 12 |
| **Boolean Status Fields** | 8 |
| **Performance Monitoring Points** | 7 |

---

## 🔧 Database Access Points

- **SQL Web Interface:** http://localhost:8095
- **Main Application:** Integrated database operations
- **File Location:** `enhanced_kyc.db` in project root
- **Database Engine:** SQLite (No server required)

---

*This database schema supports complete KYC verification workflow with comprehensive fraud detection, performance monitoring, and audit capabilities.* 