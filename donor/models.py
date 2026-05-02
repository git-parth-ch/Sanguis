from django.db import models
from django.contrib.auth.models import User

class Donor(models.Model):
    user=models.OneToOneField(User,on_delete=models.CASCADE)
    profile_pic= models.ImageField(upload_to='profile_pic/Donor/',null=True,blank=True)

    
    bloodgroup=models.CharField(max_length=10)
    

    address = models.CharField(max_length=40)
    mobile = models.CharField(max_length=20,null=False)
   
    @property
    def get_name(self):
        return self.user.first_name+" "+self.user.last_name
    @property
    def get_instance(self):
        return self
    def __str__(self):
        return self.user.first_name

class BloodDonate(models.Model): 
    donor=models.ForeignKey(Donor,on_delete=models.CASCADE)   
    disease=models.CharField(max_length=100,default="Nothing")
    age=models.PositiveIntegerField()
    bloodgroup=models.CharField(max_length=10)
    unit=models.PositiveIntegerField(default=0)
    status=models.CharField(max_length=20,default="Pending")
    date=models.DateField(auto_now=True)
    def __str__(self):
        return str(self.donor)

# --- NEW FEATURES MODELS ---

class Appointment(models.Model):
    """Scheduling for blood donations"""
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE)
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    status = models.CharField(max_length=20, default="Scheduled") # Scheduled, Completed, Cancelled
    created_at = models.DateTimeField(auto_now_add=True)

class DonorCertificate(models.Model):
    """Stores donation achievements/certificates"""
    donor = models.ForeignKey(Donor, on_delete=models.CASCADE)
    donation = models.OneToOneField(BloodDonate, on_delete=models.CASCADE)
    certificate_id = models.CharField(max_length=100, unique=True)
    issued_date = models.DateField(auto_now_add=True)