# Sanguis Blood Bank Management System 

![Sanguis Banner](https://img.shields.io/badge/Sanguis-Blood%20Bank-E53935?style=for-the-badge)
![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=green)
![Flutter](https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-005C84?style=for-the-badge&logo=mysql&logoColor=white)

Sanguis is a modern, full-stack Blood Bank Management System designed to bridge the gap between donors, patients, and blood bank administrators. It features a robust **Django Web Backend** paired with a beautiful cross-platform **Flutter Mobile Application**.

##  Key Technologies
* **Backend Framework:** Django (Python)
* **Mobile Application:** Flutter (Dart)
* **Web Frontend:** HTML5, CSS3, JavaScript (Linear-style Modern UI)
* **Database:** MySQL (DBMS with ACID compliance)
* **Configuration:** Environment Variables (`python-dotenv`)

##  Cross-Platform Architecture

Sanguis operates on a dual-interface architecture:
1. **Web Administrative Portal:** A comprehensive web dashboard for Hospital Admins to manage blood stocks, approve donations, view audit logs, and oversee all operations.
2. **Mobile Application (Flutter):** A sleek mobile app designed for Donors and Patients. Users can register, book donation appointments, request blood, and check their application status seamlessly from their Android/iOS devices. The mobile app communicates directly with the Django backend via secure REST APIs.

##  Core Features

###  Administrative & Clinical Operations
* **Role-Based Access Control:** Distinct portals for Admins, Donors, and Patients.
* **Clinical Intelligence:** Automated blood compatibility matrix (e.g., A+ can be fulfilled by A+, A-, O+, O-).
* **Inventory Management:** Real-time stock tracking by group (ml) with automated critical stock alerts.
* **DBMS Advanced Integration:** Employs stored procedures, SQL views, triggers, and comprehensive transaction atomicity to prevent race conditions during stock deductions.
* **Audit Logging:** System-wide tracking of stock changes, logins, and approvals.

###  Donor Portal (Web & Mobile)
* **Registration & Profiles:** Quick onboarding with detailed health profiles.
* **Appointment Booking:** Schedule blood donation slots easily from the mobile app or web.
* **Donation History:** Track all past and pending donations.
* **Digital Certificates:** Printable achievement records for recurring donors.

###  Patient Portal (Web & Mobile)
* **Blood Requests:** Formal system to request specific blood units with real-time status tracking (Pending, Approved, Rejected).
* **Medical Profiles:** Keep track of underlying diseases, assigned doctors, and hospital addresses.

##  Local Setup & Installation

### 1. Database Configuration (MySQL)
Ensure MySQL is running on your machine and create a new database for the project.
```sql
CREATE DATABASE sanguis_db;
```

### 2. Django Backend Setup
```bash
# Clone the repository
git clone https://github.com/git-parth-ch/Sanguis.git
cd Sanguis/bloodbankmanagement

# Create a virtual environment and install dependencies
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt

# Environment Setup
cp .env.example .env
# --> Edit the .env file with your MySQL credentials and Secret Key

# Run Migrations and Start the Server
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

### 3. Flutter Mobile App Setup
The Flutter project is located inside the `/app` directory.

```bash
cd app
flutter pub get

# Run the app on an emulator or connected device
flutter run
```
*Note: The Flutter app dynamically connects to the Django API. If running on an Android Emulator, it automatically routes to `10.0.2.2:8000`. If testing on a physical device, update `ApiConstants.baseUrl` in `lib/api_constants.dart` with your machine's local IPv4 address.*

##  Security Measures
* **Environment Variables:** Sensitive data like `SECRET_KEY`, database passwords, and email credentials are mathematically isolated from the codebase using `.env`.
* **Transaction Locking:** Uses Django's `select_for_update()` to implement row-level locking, ensuring safe concurrent modifications to the blood inventory.
* **CSRF Protection:** Web forms are protected via CSRF tokens, while mobile API endpoints are intentionally exempted and designed for token/session-based expansion.

