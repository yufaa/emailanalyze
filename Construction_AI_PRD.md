# Product Requirement Documents: AI-Powered Construction Lead Analyzer

This document outlines the Product Requirement Documents (PRD) for the AI-Powered Construction Lead Analyzer, split into two phases: the **Minimum Viable Product (MVP)** and the **Complete Project (V1.0)**.

---

# Part 1: PRD - Minimum Viable Product (MVP)

## 1. Executive Summary
The goal of the MVP is to prove the technical feasibility of using LLMs to parse Polish-language construction reports and extract actionable lead data. It focuses on core automation: from email ingestion to structured JSON output with basic routing.

## 2. Project Goals
* Automate the extraction of investment data from Polish emails.
* Reduce manual data entry for sales teams.
* Implement basic regional assignment logic.
* Demonstrate successful JSON integration.

## 3. Functional Requirements

### 3.1 Email Retrieval (Basic)
* **Source:** Connection to a single Microsoft 365 or Gmail inbox via API.
* **Trigger:** Periodic polling (e.g., every 10 minutes) for unread messages.
* **Input:** Extract text from the email body and subject line.
* **Attachment Support:** Basic text extraction from PDF files (OCR not required for MVP if text is selectable).

### 3.2 AI Content Analysis (Core)
* **Language:** Native support for Polish.
* **Entity Extraction:**
    * Investment Type (e.g., residential, industrial).
    * Location (City/Voivodeship).
    * Investor Name.
    * Contact Info (Name, Phone, Email) found in the body.
* **Output:** Valid JSON object.

### 3.3 Priority & Routing
* **Scoring:** Simple rule-based scoring (e.g., if "Industrial" -> HIGH).
* **Routing:** Hardcoded mapping of 16 Polish Voivodeships to 3-5 Sales Regions.

### 3.4 Duplicate Prevention
* **Logic:** Basic check against a database for the same Investor + City combination within the last 90 days.

## 4. Technical Constraints
* **LLM:** OpenAI GPT-4o or similar high-performing model for Polish.
* **Database:** Simple SQL database (PostgreSQL/SQLite) for logging and duplicate checks.

---

# Part 2: PRD - Complete Project (V1.0)

## 1. Executive Summary
The Complete Project expands the MVP into a production-hardened system with advanced document processing, editable business logic, and sophisticated geographic intelligence.

## 2. Project Goals
* Achieve >95% accuracy in lead extraction.
* Enable business users to modify priority and routing rules without code changes.
* Handle complex multi-page attachments and scanned documents.
* Provide a robust API for 3rd party CRM integration.

## 3. Functional Requirements

### 3.1 Advanced Email & Attachment Handling
* **Connectivity:** Support for IMAP, M365, and Gmail simultaneously.
* **OCR Integration:** Use AWS Textract or Azure Form Recognizer for scanned PDFs and DOCX files.
* **Metadata:** Track email headers (sender reputation, timestamp) for priority weighting.

### 3.2 Enhanced AI Analysis
* **Project Scale:** Extraction of numerical values (e.g., square meters, budget, number of units).
* **Investment Stage:** Categorization (e.g., Planning, Permitting, Under Construction).
* **Role Identification:** Distinguish between Architect, General Contractor, and Investor.
* **Confidence Scoring:** AI returns a confidence score for each field; low confidence triggers a "Review Required" flag in the JSON.

### 3.3 Dynamic Priority & Routing Engine
* **Rule Manager:** A simple UI or configuration file to edit keywords, weights, and scoring thresholds.
* **Advanced Geocoding:** Integration with Google Maps API or OpenStreetMap to resolve ambiguous locations (e.g., "near Krakow") into precise coordinates or regions.
* **Conflict Resolution:** Logic for when multiple representatives might overlap.

### 3.4 Advanced Duplicate Logic
* **Fuzzy Matching:** Identify duplicates even if names are spelled slightly differently (e.g., "Budimex S.A." vs "Budimex").
* **History Check:** Verify if a lead was analyzed within the last 3 months across all sources.

### 3.5 Output & Integration
* **JSON Schema:** Fully customizable schema with versioning.
* **Webhooks:** Immediate POST requests to a CRM (e.g., Salesforce, HubSpot) upon processing.
* **Dashboard:** A basic monitoring view showing processing volume, success rates, and lead distribution.

## 4. Non-Functional Requirements
* **Security:** GDPR compliance (RODO) for processing personal data (names/phones).
* **Scalability:** Ability to handle 1000+ reports per day.
* **Logging:** Full audit trail of email -> analysis -> JSON result.

## 5. Success Metrics
* **Processing Time:** Under 60 seconds from email receipt to JSON output.
* **Accuracy:** Manual audit shows no more than 5% error rate in contact data.
* **Automation Rate:** 90% of emails processed without manual intervention.
