# InstaSync-Pipeline: Automated Social Media to WhatsApp Integration

## Executive Summary
A robust, Python-based integration pipeline designed to bridge social media activity with instant messaging endpoints. The system automates content monitoring and delivery by orchestrating multiple third-party APIs into a seamless data flow. 

**Developed by Roye Schechter** *Electrical Engineering & Computer Science Student at the Hebrew University of Jerusalem*.

---

## System Architecture
The system operates as a continuous **Data Pipeline (ETL-inspired)**:
1. **Extraction (API Polling):** Periodically polls the Instagram Scraper API to retrieve metadata from targeted profiles.
2. **Transformation & Logic:** Processes raw JSON responses and filters content based on unique identifiers to determine new activity.
3. **State Management (Idempotency):** Implements a local persistence layer (`seen_ids.txt`) to ensure data is processed exactly once, preventing duplicate notifications.
4. **Delivery:** Dispatches formatted alerts and media links to a WhatsApp endpoint via the Green API.

## Key Engineering Features
* **Persistent State Handling:** Uses file-based caching to maintain state across system restarts, ensuring zero data duplication and high reliability.
* **Modular Design:** The codebase is architected with clear separation between core logic and API integration, allowing for future scalability to other social platforms.
* **Resource Optimization:** Implements calculated polling intervals to respect external API rate limits and minimize cloud compute costs.
* **Deployment Ready:** Optimized for 24/7 operation on cloud platforms (PaaS) such as Render or Microsoft Azure.

## Tech Stack
* **Language:** Python 3.13
* **Data Integration:** RESTful APIs (RapidAPI & Green API)
* **Environment:** Git-controlled, cloud-compatible architecture
* **Dependencies:** Managed via `requirements.txt` for consistent environment replication

## Project Structure
* `main.py`: The central orchestration engine and logic controller.
* `requirements.txt`: Dependency manifest for environment setup.
* `seen_ids.txt`: Local database for state persistence and duplicate prevention.

---
*Note: This project was developed as part of a continuous learning journey in system integration and backend engineering.*