"""
Sanguis Blood Bank — Mock Data Seeder (V2 - Advanced Features)
Run: python seed_mock_data.py
"""
import os, sys, django, uuid, random
from datetime import date, timedelta, datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bloodbankmanagement.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth.models import User, Group
from django.db import transaction
from blood.models import Stock, BloodRequest, StockUnit, AuditLog, EmergencyAlert
from donor.models import Donor, BloodDonate, Appointment, DonorCertificate
from patient.models import Patient

def ensure_group(name):
    g, _ = Group.objects.get_or_create(name=name)
    return g

def make_user(first, last, uname, pwd):
    if User.objects.filter(username=uname).exists():
        return User.objects.get(username=uname)
    return User.objects.create_user(username=uname, password=pwd, first_name=first, last_name=last)

# ── 0. Blood Stock ───────────────────────────────────────────────────────────
print("Syncing blood stock...")
stock_levels = {"O+": 320, "O-": 85, "A+": 240, "A-": 60, "B+": 180, "B-": 45, "AB+": 70, "AB-": 25}
for bg, units in stock_levels.items():
    s, _ = Stock.objects.get_or_create(bloodgroup=bg)
    s.unit = units; s.save()

# ── 1. Setup Users ───────────────────────────────────────────────────────────
print("Setting up groups and users...")
donor_group = ensure_group("DONOR")
patient_group = ensure_group("PATIENT")
admin_user = User.objects.filter(is_superuser=True).first()

# ── 2. Donors ────────────────────────────────────────────────────────────────
DONORS = [
    ("Aarav",  "Sharma", "aarav.sharma",  "donor@123", "O+",  "Bhopal",    "9876543210"),
    ("Priya",  "Nair",   "priya.nair",    "donor@123", "A+",  "Mumbai",    "9845012345"),
    ("Rohan",  "Mehta",  "rohan.mehta",   "donor@123", "B+",  "Delhi",     "9812345670"),
    ("Sneha",  "Patel",  "sneha.patel",   "donor@123", "AB+", "Ahmedabad", "9823456789"),
    ("Vikram", "Rao",    "vikram.rao",    "donor@123", "O-",  "Bangalore", "9800123456"),
]
donor_objs = []
for f, l, u, p, bg, ad, mo in DONORS:
    usr = make_user(f, l, u, p); usr.groups.add(donor_group)
    d, _ = Donor.objects.get_or_create(user=usr, defaults=dict(bloodgroup=bg, address=ad, mobile=mo))
    donor_objs.append(d)

# ── 3. Appointments ──────────────────────────────────────────────────────────
print("\nSeeding Appointments...")
APPOINTMENTS = [
    (0, date.today() + timedelta(days=1), "10:00:00", "Scheduled"),
    (1, date.today() + timedelta(days=2), "14:30:00", "Scheduled"),
    (2, date.today() - timedelta(days=1), "11:00:00", "Completed"),
    (3, date.today() + timedelta(days=5), "09:15:00", "Scheduled"),
    (4, date.today() - timedelta(days=2), "16:00:00", "Cancelled"),
]
for d_idx, dte, tme, stat in APPOINTMENTS:
    Appointment.objects.get_or_create(
        donor=donor_objs[d_idx], appointment_date=dte, appointment_time=tme,
        defaults={'status': stat}
    )
print(f"  Generated {len(APPOINTMENTS)} donor appointments")

# ── 4. Audit Logs ────────────────────────────────────────────────────────────
print("Seeding Audit Logs...")
LOGS = [
    ("STOCK_UPDATE", "Stock", 1, "Manually updated O+ stock level"),
    ("REQUEST_APPROVE", "BloodRequest", 5, "Approved 400ml O+ for Rahul Gupta"),
    ("DONATION_APPROVE", "BloodDonate", 2, "Approved 450ml A+ donation from Priya Nair"),
    ("LOGIN", "User", 1, "Admin logged in from 192.168.1.1"),
    ("EMERGENCY_ALERT", "EmergencyAlert", 1, "Broadcasted SOS for O- shortage"),
]
for act, tbl, rid, desc in LOGS:
    AuditLog.objects.create(action_by=admin_user, action_type=act, table_name=tbl, record_id=rid, description=desc)
print(f"  Generated {len(LOGS)} system audit logs")

# ── 5. Stock Units (Expiry Tracking) ──────────────────────────────────────────
print("Seeding Stock Units (Expiry tracking)...")
for bg in stock_levels.keys():
    # Create some fresh and some near-expiry units
    StockUnit.objects.create(bloodgroup=bg, unit=450, expiry_date=date.today() + timedelta(days=30), donor=donor_objs[0])
    StockUnit.objects.create(bloodgroup=bg, unit=450, expiry_date=date.today() + timedelta(days=2), donor=donor_objs[1])
print(f"  Generated {len(stock_levels)*2} individual stock units with expiry dates")

# ── 6. Certificates ──────────────────────────────────────────────────────────
print("Seeding Donor Certificates...")
approved_donations = BloodDonate.objects.filter(status='Approved')
for donation in approved_donations[:3]:
    DonorCertificate.objects.get_or_create(
        donor=donation.donor, donation=donation,
        defaults={'certificate_id': f"CERT-{uuid.uuid4().hex[:8].upper()}"}
    )
print(f"  Generated {min(3, approved_donations.count())} donation certificates")

print("\n" + "="*50)
print("ADVANCED MOCK DATA SEED COMPLETE")
print("="*50)
print(f"  Appointments: {Appointment.objects.count()}")
print(f"  Audit Logs  : {AuditLog.objects.count()}")
print(f"  Stock Units : {StockUnit.objects.count()}")
print(f"  Certificates: {DonorCertificate.objects.count()}")
print("="*50)
