from django.db import models
from django.contrib.auth.models import User
from patient import models as pmodels
from donor import models as dmodels
class Stock(models.Model):
    bloodgroup=models.CharField(max_length=10)
    unit=models.PositiveIntegerField(default=0)
    def __str__(self):
        return self.bloodgroup

class BloodRequest(models.Model):
    request_by_patient=models.ForeignKey(pmodels.Patient,null=True,on_delete=models.CASCADE)
    request_by_donor=models.ForeignKey(dmodels.Donor,null=True,on_delete=models.CASCADE)
    patient_name=models.CharField(max_length=30)
    patient_age=models.PositiveIntegerField()
    reason=models.CharField(max_length=500)
    bloodgroup=models.CharField(max_length=10)
    unit=models.PositiveIntegerField(default=0)
    status=models.CharField(max_length=20,default="Pending")
    date=models.DateField(auto_now=True)
    def __str__(self):
        return self.bloodgroup

# --- NEW FEATURES MODELS ---

class StockUnit(models.Model):
    """Tracks individual units of blood for expiry purposes"""
    bloodgroup = models.CharField(max_length=10)
    unit = models.PositiveIntegerField(default=1) # 1 unit = ~450ml
    collection_date = models.DateField(auto_now_add=True)
    expiry_date = models.DateField()
    is_used = models.BooleanField(default=False)
    donor = models.ForeignKey(dmodels.Donor, on_delete=models.SET_NULL, null=True)

    def is_expired(self):
        from datetime import date
        return date.today() > self.expiry_date

class AuditLog(models.Model):
    """Generic audit trail for all system actions"""
    action_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    action_type = models.CharField(max_length=50) # e.g., 'STOCK_UPDATE', 'REQUEST_APPROVE'
    table_name = models.CharField(max_length=50)
    record_id = models.IntegerField()
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

class EmergencyAlert(models.Model):
    """SOS broadcasts for critical blood shortages"""
    bloodgroup = models.CharField(max_length=10)
    message = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

        