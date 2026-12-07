# SupplyChainSync — Inventory Management System

[![Live Demo](https://img.shields.io/badge/Live_Demo-Render-00897B?style=for-the-badge&logo=render&logoColor=white)](https://inventory-mangement-s9ze.onrender.com/)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white) ![HTML](https://img.shields.io/badge/HTML-E34F26?logo=html5&logoColor=white) ![CSS](https://img.shields.io/badge/CSS-1572B6?logo=css3&logoColor=white) ![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?logo=javascript&logoColor=black) ![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)

SupplyChainSync is a collaborative web application designed to manage inventory and orders across the clothing supply chain. It provides a centralized platform for monitoring stock, managing products and coordinating transactions between manufacturers, wholesalers, retailers and customers.

## 🚀 Features

- Registration and login with four user roles.
- Dedicated dashboards for different supply chain participants.
- Product catalogue creation and editing, including image uploads.
- Inventory updates, stock monitoring and availability checks.
- Order placement, processing, completion and receipt.
- Notifications and low-stock indicators.
- Input validation and structured business workflows.

## 🌐 Live Demo

**[Launch SupplyChainSync](https://inventory-mangement-s9ze.onrender.com/)** — original collaborative application hosted on Render.

## 🛠️ Tech Stack

| Component       | Technology            |
| --------------- | --------------------- |
| Programming     | Python                |
| User interface  | HTML, CSS, JavaScript |
| Database        | SQLite                |
| Deployment      | Render                |
| Version control | GitHub                |

## 📌 System Design

- Modular organization of application logic, data models, forms and utility functions.
- Relational database design covering users, products, inventory, orders, order items and notifications.
- Role-based access to application workflows.
- Separation of web pages, styling and application logic for easier maintenance.

### UML Diagrams

<details>
<summary>Activity Diagram</summary>

![Activity diagram](docs/activity-diagram.png)

</details>

<details>
<summary>Sequence Diagram</summary>

![Sequence diagram](docs/sequence-diagram.png)

</details>

## 📷 Application Interface

Explore the [live application](https://inventory-mangement-s9ze.onrender.com/) to view its interface.

## ⚠️ Note on Data Persistence

This application currently uses SQLite for simplicity. When deployed on platforms like Render (free tier), the file system may reset, which can result in temporary data loss.  
In a production environment, this would be replaced with a persistent database such as PostgreSQL.

## 🎯 Key Learnings

- Understanding inventory management and supply chain business processes.
- Designing web application interfaces and role-based workflows.
- Applying relational database concepts to inventory and order records.
- Understanding software system design through UML diagrams.
- Collaborating on application development using Replit and exploring cloud deployment.

## 👥 Team Credits

Developed collaboratively as an academic project by [Sivaranjani G](https://github.com/sivaranjaniganapathy) and [Shakti sivakumar](https://github.com/shakti-siva).
