from django.contrib import admin

from .models import Donor, BloodDonate, Appointment, DonorCertificate

admin.site.register(Donor)
admin.site.register(BloodDonate)
admin.site.register(Appointment)
admin.site.register(DonorCertificate)
