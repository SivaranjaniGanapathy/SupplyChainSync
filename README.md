# SupplyChainSync

### Inventory & Supply Chain Management System

*Connecting the clothing supply chain through a shared digital workspace.*

[![Live Demo](https://img.shields.io/badge/Live_Demo-Launch_Application-00897B?style=for-the-badge&logo=render&logoColor=white)](https://inventory-mangement-s9ze.onrender.com/)

![Python](https://img.shields.io/badge/Python-3.11+-3776AB) ![HTML](https://img.shields.io/badge/HTML-CSS%20%26%20JavaScript-E34F26) ![SQLite](https://img.shields.io/badge/Database-SQLite-003B57) ![Project](https://img.shields.io/badge/Project-Collaborative-64748B)

## Project overview

SupplyChainSync is a collaborative academic web application developed using Replit to explore how digital inventory and order management can improve coordination across a multi-tier clothing supply chain. It brings manufacturers, wholesalers, retailers and customers into one application.

## Live application

**[Explore the original collaborative deployment on Render](https://inventory-mangement-s9ze.onrender.com/)**

The live demo is the original team deployment; this repository is a portfolio edition of the shared academic project. The deployed version may differ from the source here.

## Business problem

Disconnected stock records and manual order tracking can make it difficult to monitor availability and coordinate between suppliers and buyers. The application brings these activities into a shared interface with role-specific dashboards.

## Proposed solution

A centralized workspace for tracking products, stock and orders, with dedicated views for each participant. The goal is to reduce fragmented record keeping and improve visibility across the supply chain.

## Key features

- User registration and login with four business roles.
- Product catalogue management and image uploads.
- Stock tracking and low-stock indicators.
- Order placement, processing, completion and receipt workflows.
- Notifications and role-specific dashboards.

## Business workflow

```mermaid
flowchart LR
    M[Manufacturer] --> W[Wholesaler]
    W --> R[Retailer]
    R --> C[Customer]
```

Conceptual supply chain flow; orders and inventory records support coordination between participants.

| Role | Main responsibilities |
| --- | --- |
| Manufacturer | Manage products, inventory and incoming orders |
| Wholesaler | Monitor stock and coordinate orders |
| Retailer | Track inventory and fulfil orders |
| Customer | Place and track orders |

## System design

The application stores users, products, inventory, orders, order items and notifications in a relational database.

<details>
<summary>Sequence diagram</summary>

![Sequence diagram](docs/sequence-diagram.png)

</details>

<details>
<summary>Activity diagram</summary>

![Activity diagram](docs/activity-diagram.png)

</details>

## Technology overview

Python, HTML, CSS, JavaScript and SQLite. Developed using Replit. The underlying web framework and database libraries are listed in `requirements.txt` for reproducibility.

## Project structure

```text
SupplyChainSync/
├── app.py, main.py       # Application entry points
├── models.py            # Database models
├── routes.py            # Application workflows
├── forms.py             # Input forms
├── filters.py, utils.py # Helpers
├── templates/           # Web pages
├── static/              # Styles and scripts
├── docs/                # Original UML diagrams
└── requirements.txt     # Dependencies
```

## Run locally

Use Python 3.11 or later. From the project directory:

```bash
python -m venv .venv
```

Activate on Windows PowerShell with `.venv\Scripts\Activate.ps1` or on macOS/Linux with `source .venv/bin/activate`.

```bash
python -m pip install -r requirements.txt
python main.py
```

Open http://localhost:5000 and register a test account. A fresh local SQLite database is created automatically. Set a strong `SESSION_SECRET` environment variable for persistent sessions; the local fallback is randomly generated at startup.

## Future enhancements

- Persistent hosted database storage.
- Expanded reporting and inventory analytics.
- End-to-end workflow testing and access-control review.

<details>
<summary>Portfolio source status</summary>

This is an academic prototype. The packaged source has not been runtime-tested and lacks `customer/orders.html` and `notifications.html`, which are referenced by routes. These limitations apply to this source package; the internal workflows of the original Render deployment have not been independently verified.

</details>

## Team credits

Developed collaboratively by [Sivaranjani G](https://github.com/sivaranjaniganapathy) and [@shakti-siva](https://github.com/shakti-siva) using Replit.

[Original collaborative repository](https://github.com/shakti-siva/Inventory-Management-System).
