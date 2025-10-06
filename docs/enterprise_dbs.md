# Enterprise Databases

## 🧠 **I. Core Master Databases (Enterprise Master Data Management Layer)**

These hold the *“single source of truth”* for key business entities — reused across all systems (ERP, CRM, SCM, HRMS, etc.).

| Database Name                             | Also Called                | Key Entities / Attributes                                                                         | Used By                         |
| ----------------------------------------- | -------------------------- | ------------------------------------------------------------------------------------------------- | ------------------------------- |
| **Customer Master Database (CMD)**        | Customer 360, Client DB    | Customer IDs, contact info, addresses, billing preferences, contracts, credit limits, GST/Tax IDs | Sales, CRM, Finance             |
| **Vendor Master Database (VMD)**          | Supplier Database          | Vendor IDs, payment terms, bank details, TIN/GST, PAN, rating, certifications                     | Procurement, Finance            |
| **Product Master Database (PMD)**         | Item Master                | SKUs, item codes, descriptions, units, categories, BOM (Bill of Materials)                        | Inventory, Manufacturing, Sales |
| **Employee Master Database (EMD)**        | HR Core DB                 | Employee details, ID, department, role, salary, contact info, benefits                            | HR, Payroll, IT                 |
| **Asset Master Database (AMD)**           | Fixed Asset Register       | Asset ID, type, cost, depreciation, location, maintenance schedule                                | Finance, Operations, IT         |
| **Partner Master Database (PRMD)**        | Partner Registry           | Channel partners, distributors, affiliates, joint ventures, agreements                            | Business Development, Legal     |
| **Account Master Database (ACMD)**        | Ledger / Chart of Accounts | Account codes, types, cost centers, GL mappings                                                   | Finance, Audit                  |
| **Location / Site Master Database (LMD)** | Branch DB, Warehouse DB    | Site codes, geolocation, ownership, capacity, jurisdiction                                        | Logistics, HR, Compliance       |

---

## 💰 **II. Finance & Accounting Databases**

These manage all monetary and compliance data, often synchronized with ERP systems (SAP FI/CO, Oracle Financials, etc.).

| Database Name                     | Contents                                               | Related Modules     |
| --------------------------------- | ------------------------------------------------------ | ------------------- |
| **Accounts Receivable DB (ARDB)** | Customer invoices, payments, aging, collection history | Sales, CRM          |
| **Accounts Payable DB (APDB)**    | Vendor invoices, payments, credit notes                | Procurement         |
| **General Ledger DB (GLDB)**      | All journal entries, account balances                  | Finance             |
| **Taxation DB**                   | GST, VAT, TDS, Withholding Tax records                 | Finance, Compliance |
| **Expense Management DB**         | Employee claims, reimbursements, travel costs          | HR, Finance         |
| **Audit Trail DB**                | Change logs, approvals, document history               | Compliance, Audit   |

---

## 🧾 **III. Procurement & Supply Chain Databases**

Covers all sourcing, logistics, and vendor relations.

| Database Name                          | Description                                   | Connected Systems        |
| -------------------------------------- | --------------------------------------------- | ------------------------ |
| **Purchase Order Database (PODB)**     | All PO records, statuses, terms               | ERP, Procurement         |
| **Requisition Database (REQDB)**       | Purchase requests, approvals                  | ERP, Workflow            |
| **Goods Receipt Database (GRDB)**      | Goods received vs. ordered                    | Warehouse, Inventory     |
| **Inventory / Stock Database (INVDB)** | Stock levels, batch numbers, shelf life       | Warehouse, Manufacturing |
| **Logistics & Shipment DB**            | Shipment IDs, tracking, carriers, E-way bills | Logistics, ERP           |
| **Vendor Performance DB**              | Supplier rating, SLA, delivery time, quality  | Procurement, Compliance  |
| **Contract & SLA DB**                  | Procurement agreements, renewals, milestones  | Legal, Procurement       |

---

## 🧮 **IV. Sales, Marketing & CRM Databases**

These hold all customer-facing and revenue-side data.

| Database Name               | Description                                     | Common Platforms            |
| --------------------------- | ----------------------------------------------- | --------------------------- |
| **Lead & Prospect DB**      | Potential customers, lead source, status        | CRM (Salesforce, HubSpot)   |
| **Opportunity / Deal DB**   | Opportunities, pipeline stages, win probability | CRM, Sales                  |
| **Quotation & Proposal DB** | Price offers, validity, terms                   | CRM, Sales                  |
| **Sales Order DB (SODB)**   | Confirmed customer orders                       | ERP, Finance                |
| **Billing / Invoicing DB**  | Customer bills, taxes, payment terms            | ERP                         |
| **Customer Feedback DB**    | Surveys, CSAT, NPS                              | CRM, Support                |
| **Marketing Campaign DB**   | Campaign data, ad spend, ROI, segments          | Marketing Automation Tools  |
| **Customer Interaction DB** | Emails, chats, calls, support tickets           | CRM, Contact Center Systems |
| **Loyalty / Rewards DB**    | Points, redemptions, member tiers               | Retail, BFSI, Hospitality   |

---

## 👩‍💼 **V. Human Resources & People Databases**

Used for managing workforce lifecycle.

| Database Name                  | Description                                   | Submodules                |
| ------------------------------ | --------------------------------------------- | ------------------------- |
| **Employee Profile DB**        | Core employee demographics, IDs, designations | HR Core                   |
| **Recruitment DB**             | Candidate pipeline, applications, interviews  | ATS (Workday, Greenhouse) |
| **Attendance & Leave DB**      | Punch-in/out, leave requests, approvals       | HRMS                      |
| **Payroll DB**                 | Salary structures, tax deductions, pay slips  | HRMS, Finance             |
| **Training & L&D DB**          | Courses, participation, certifications        | HR, L&D                   |
| **Performance & Appraisal DB** | KPIs, goals, feedbacks                        | HR, Leadership            |
| **Exit / Offboarding DB**      | Resignations, clearance, asset return         | HR, IT                    |

---

## ⚙️ **VI. IT, Security & Infrastructure Databases**

Houses information about systems, users, and assets.

| Database Name                 | Description                                  | Examples                           |
| ----------------------------- | -------------------------------------------- | ---------------------------------- |
| **User Access & Identity DB** | Access rights, credentials, SSO tokens       | LDAP, Keycloak, Active Directory   |
| **IT Asset Inventory DB**     | Hardware, software, licenses                 | CMDB (Configuration Management DB) |
| **Incident / Ticket DB**      | Helpdesk and issue resolution logs           | ServiceNow, Jira                   |
| **Change Request DB**         | Records all system and configuration changes | DevOps Systems                     |
| **System Monitoring DB**      | Logs, performance metrics                    | Prometheus, Grafana, ELK           |
| **Backup & Recovery DB**      | Backup schedules, restore points             | IT Ops                             |

---

## 📦 **VII. Operations, Manufacturing & Quality Databases**

For enterprises with production or operations units.

| Database Name                  | Description                            | Submodules                      |
| ------------------------------ | -------------------------------------- | ------------------------------- |
| **Work Order DB**              | Job orders, status, completion         | Manufacturing Execution Systems |
| **Production Planning DB**     | Capacity, schedules, demand forecasts  | ERP (PP Module)                 |
| **Quality Control DB**         | Inspection results, defect logs        | QA Systems                      |
| **Maintenance DB**             | Preventive maintenance, breakdown logs | CMMS                            |
| **Inventory & Warehouse DB**   | Storage, material handling             | WMS                             |
| **BOM (Bill of Materials) DB** | Product structure, part dependencies   | ERP, PLM                        |

---

## 📊 **VIII. Strategy, Planning & Analytics Databases**

Used for enterprise intelligence, forecasting, and insights.

| Database Name                   | Description                                   | Examples                      |
| ------------------------------- | --------------------------------------------- | ----------------------------- |
| **Data Warehouse (EDW)**        | Centralized analytical store from all sources | Snowflake, BigQuery, Redshift |
| **Data Lake / Lakehouse**       | Raw + processed unstructured data             | Hadoop, Delta Lake, MinIO     |
| **BI & Reporting DB**           | Dashboards, KPI reports, analytics models     | Power BI, Tableau, Superset   |
| **Forecasting / Predictive DB** | AI/ML models’ input-output data               | MLFlow, SageMaker             |
| **Risk Management DB**          | Enterprise risks, mitigations, incidents      | GRC Platforms                 |

---

## 🧱 **IX. Legal, Compliance & Governance Databases**

Essential for regulated industries like BFSI, Healthcare, Manufacturing.

| Database Name                 | Description                                  | Contains                  |
| ----------------------------- | -------------------------------------------- | ------------------------- |
| **Regulatory Compliance DB**  | Audit logs, compliance reports               | RBI, SEBI, GDPR, SOX data |
| **Contract & Legal DB**       | Agreements, NDAs, litigation records         | Legal Department          |
| **Data Privacy & Consent DB** | User consents, DPA records                   | DPO, Legal                |
| **Audit Trail DB**            | Change logs across systems                   | All departments           |
| **Policy Management DB**      | Company policies, versions, enforcement logs | HR, Legal, IT             |

---

## 🌍 **X. External / Partner / Ecosystem Databases**

Used for collaborations and integrations.

| Database Name                  | Description                                   | Used By             |
| ------------------------------ | --------------------------------------------- | ------------------- |
| **Partner Ecosystem DB**       | Partner profiles, SLAs, APIs                  | Alliances, BizDev   |
| **Supplier Collaboration DB**  | Shared data on supply & payments              | Procurement         |
| **Customer Portal DB**         | External access for customers                 | Sales, IT           |
| **Third-Party Integration DB** | Data shared with vendors (CRM, HRMS, etc.)    | IT, API Gateway     |
| **Regulatory Reporting DB**    | Submissions to govt portals (GSTN, ROC, etc.) | Compliance, Finance |

---

## 🧬 **XI. Knowledge, Content & Communication Databases**

For enterprise information management.

| Database Name                | Description                      | Examples                  |
| ---------------------------- | -------------------------------- | ------------------------- |
| **Document Management DB**   | PDFs, reports, invoices, POs     | Alfresco, SharePoint      |
| **Knowledge Base / Wiki DB** | SOPs, FAQs, manuals              | Confluence, Notion        |
| **Email & Communication DB** | Email logs, chat histories       | Exchange, Slack, MS Teams |
| **Media Asset DB**           | Marketing videos, banners, logos | DAM Systems               |
| **Policy & SOP Repository**  | Procedures and guidelines        | HR, Legal, Compliance     |

---

## 🧩 **XII. Department-Wise Summary**

| Department      | Typical Databases                          |
| --------------- | ------------------------------------------ |
| **Finance**     | GLDB, ARDB, APDB, Tax DB, Audit DB         |
| **Sales**       | Customer Master, Lead DB, Sales Order DB   |
| **Procurement** | Vendor Master, PO DB, GRN DB               |
| **HR**          | Employee Master, Payroll DB, Attendance DB |
| **IT**          | Identity DB, Asset DB, Incident DB         |
| **Operations**  | Inventory DB, Work Order DB, QC DB         |
| **Marketing**   | Campaign DB, CRM DB, Lead DB               |
| **Compliance**  | Audit DB, Legal DB, Regulatory DB          |

---

## ⚡ **XIII. Integration / Interconnect Layer**

Most enterprises maintain integration middleware databases for syncing all these sources:

* **ETL/ELT Logs DB** – data ingestion and transformation tracking
* **API Gateway DB** – API usage, access, errors
* **Event Stream DB** – Kafka topics, message queues
* **Metadata DB** – data lineage, schemas, version control
