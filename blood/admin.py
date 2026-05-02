from django.contrib import admin

from .models import Stock, BloodRequest

admin.site.register(Stock)
admin.site.register(BloodRequest)
