# 🍔 FnB Data Lakehouse Pipeline

![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)
![AWS S3](https://img.shields.io/badge/AWS_S3-Storage-FF9900?style=for-the-badge&logo=amazons3&logoColor=white)
![Databricks](https://img.shields.io/badge/Databricks-Lakehouse-FF3621?style=for-the-badge&logo=databricks&logoColor=white)
![Delta Lake](https://img.shields.io/badge/Delta_Lake-Medallion-00ADD8?style=for-the-badge&logo=apachespark&logoColor=white)
![Google Apps Script](https://img.shields.io/badge/Google_Apps_Script-Web_App-4285F4?style=for-the-badge&logo=googleappsscript&logoColor=white)

An end-to-end **Food & Beverage (F&B) Data Lakehouse** portfolio project demonstrating automated raw data ingestion to **AWS S3**, **Medallion Architecture** (`Bronze` → `Silver` → `Gold`) in **Databricks Unity Catalog**, a denormalized **One Big Table (OBT)** serving layer, and a lightweight interactive dashboard built with **Google Sheets + Google Apps Script**.

🚀 **Live Demo Dashboard:** [fnb-sales-analytics.dafasirajudin.workers.dev](https://fnb-sales-analytics.dafasirajudin.workers.dev/)

---

## 📌 Table of Contents
- [Architecture Overview](#architecture-overview)
- [Tech Stack](#tech-stack)
- [Dataset Overview](#dataset-overview)
- [Security & Hybrid Cloud Design](#security-hybrid-cloud-design)
- [Project Structure](#project-structure)
- [Data Modeling (Medallion & OBT)](#data-modeling-medallion-obt)
- [How to Run Locally (S3 Ingestion)](#how-to-run-locally-s3-ingestion)
- [Live Demo Dashboard](#live-demo-dashboard)
- [Author](#author)

---

<a id="architecture-overview"></a>
## 🏗️ Architecture Overview

![FnB Lakehouse Architecture](img/project-architecture.png)

> **Note on Hybrid Architecture:**
> Because **Databricks Free Edition** does not support Unity Catalog *External Locations / Storage Credentials* for cross-account AWS S3 mounting, this project uses a **hybrid cloud design**:
> - **AWS S3** acts as the governed cloud landing zone & raw archive (automated via `boto3`).
> - **Databricks Free Edition** runs the `fnb_lakehouse_daily_pipeline` workflow using managed Delta tables in Unity Catalog (`fnb_lakehouse`).

---

<a id="tech-stack"></a>
## 🧰 Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Data Generation** | Python 3.13 |
| **Cloud Storage & Ingestion** | `AWS S3`, `boto3`, `python-dotenv` |
| **Security / Access Control** | AWS IAM (least-privilege policy & dedicated user) |
| **Data Lakehouse & Compute** | Databricks Free Edition, Unity Catalog, Delta Lake, SQL / PySpark |
| **Orchestration** | Databricks Workflows / Jobs |
| **Serving Layer** | One Big Table (OBT) |
| **Visualization** | Google Sheets + Google Apps Script Web App |

---

<a id="dataset-overview"></a>
## 📦 Dataset Overview

The generator produces **24 raw files** across 3 domains (`data/raw/` → `s3://fnb-lakehouse-raw-dafa-2026/landing/`):

- **Master Data (`landing/master/` — 3 files)**
  - `dim_menus.csv`
  - `dim_outlets.csv`
  - `dim_promos.json`
- **Daily Transactions (`landing/daily/` — 14 files, 2026-12-14 to 2026-12-20)**
  - `orders_YYYY-MM-DD.json`
  - `order_items_YYYY-MM-DD.json`
- **Delivery Settlements (`landing/settlement/` — 7 files, 2026-12-14 to 2026-12-20)**
  - `delivery_settlement_YYYY-MM-DD.csv`

---

<a id="security-hybrid-cloud-design"></a>
## 🔐 Security & Hybrid Cloud Design

- **Least-Privilege IAM:** Dedicated IAM user (`fnb-s3-uploader`) attached to a scoped policy (`fnb-s3-landing-uploader-policy`) granting limited `List`, `Read`, and `Write` access only to `fnb-lakehouse-raw-dafa-2026/landing/*`.
- **No Hardcoded Credentials:** AWS keys are stored exclusively in a local `.env` file, loaded via `python-dotenv`, and excluded from version control using `.gitignore`.
- **Template Included:** See `.env.example` for the required environment variables.

---

<a id="project-structure"></a>
## 📁 Project Structure

```text
fnb-lakehouse-pipeline/
├── data/
│   └── raw/
│       ├── daily/                  # Daily order & item transactions (14 JSON files)
│       ├── master/                 # Dimension data: menus, outlets, promos (3 files)
│       └── settlement/             # Delivery platform settlements (7 CSV files)
├── data_generator/
│   ├── generate_fnb_data.py        # Dummy F&B dataset generator
│   └── upload_to_s3.py             # Automated ingestion to AWS S3 (boto3)
├── img/
│   └── project-architecture.png    # End-to-end architecture diagram
├── .env.example                    # Environment variables template (no secrets)
├── .gitignore                      # Excludes .env, .venv, and cache files
└── README.md                       # Project documentation
```

---

<a id="data-modeling-medallion-obt"></a>
## 🧱 Data Modeling (Medallion & OBT)

Inside Unity Catalog (`fnb_lakehouse`):

1. **Bronze Layer:** Raw ingestion of master, daily order, and settlement files.
2. **Silver Layer:** Cleaned, typed, and deduplicated orders & settlements.
3. **Quality Gate:** Automated data quality checks before publishing marts.
4. **Gold Layer (Fact Tables):**
   - `fnb_lakehouse.gold.fct_daily_outlet_pnl`
   - `fnb_lakehouse.gold.fct_promo_performance`
5. **Serving Layer (OBT):**
   - `fnb_lakehouse.gold.obt_fnb_sales_analytics` — Denormalized analytics table with pre-calculated BI metrics:
     - `net_sales` (`gross_sales - total_discount`)
     - `avg_order_value` (`gross_sales / completed_orders`)
     - `promo_order_share` (`promo_orders / completed_orders`)
     - `net_margin_pct` (`estimated_net_margin / gross_sales`)
     - `day_of_week_num`, `day_name`, `obt_refreshed_at`

---

<a id="how-to-run-locally-s3-ingestion"></a>
## 🚀 How to Run Locally (S3 Ingestion)

1. **Clone the repository**
   ```bash
   git clone [https://github.com/dafajudin/fnb-lakehouse-pipeline.git](https://github.com/dafajudin/fnb-lakehouse-pipeline.git)
   cd fnb-lakehouse-pipeline
   ```

2. **Install dependencies**
   ```bash
   pip install boto3 python-dotenv
   ```

3. **Configure environment variables**
   Copy `.env.example` to `.env` and fill in your AWS IAM credentials:
   ```env
   AWS_REGION=your_aws_region
   AWS_ACCESS_KEY_ID=your_aws_access_key_id
   AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
   S3_BUCKET=your_s3_bucket_name
   ```

4. **Upload raw files to AWS S3**
   ```bash
   python data_generator/upload_to_s3.py
   ```
   Expected output: `Total uploaded files: 24` to `s3://fnb-lakehouse-raw-dafa-2026/landing/`.

---

<a id="live-demo-dashboard"></a>
## 📊 Live Demo Dashboard

Explore the interactive F&B sales analytics dashboard (served via **Google Sheets + Google Apps Script**):

- **Dashboard URL:** [https://fnb-sales-analytics.dafasirajudin.workers.dev/](https://fnb-sales-analytics.dafasirajudin.workers.dev/)

---

<a id="author"></a>
## 👤 Author

**Muhammad Dafa Sirajudin**
- GitHub: [@dafajudin](https://github.com/dafajudin)
- LinkedIn: [linkedin.com/in/mdafasirajudin](https://linkedin.com/in/mdafasirajudin)