from django.contrib import admin
from django.urls import path,include
from django.contrib.auth.views import LogoutView,LoginView
from blood import views
from django.contrib.auth import logout
from django.shortcuts import render

def custom_logout_view(request):
    logout(request)
    return render(request, 'blood/logout.html')

urlpatterns = [
    path('admin/', admin.site.urls),

    
    path('donor/',include('donor.urls')),
    path('patient/',include('patient.urls')),

    path('',views.home_view,name=''),
    path('logout', custom_logout_view, name='logout'),

    path('afterlogin', views.afterlogin_view,name='afterlogin'),
    path('adminlogin', LoginView.as_view(template_name='blood/adminlogin.html'),name='adminlogin'),
    path('admin-dashboard', views.admin_dashboard_view,name='admin-dashboard'),
    path('admin-blood', views.admin_blood_view,name='admin-blood'),
    path('admin-donor', views.admin_donor_view,name='admin-donor'),
    path('admin-add-donor', views.admin_add_donor_view, name='admin-add-donor'),
    path('admin-patient', views.admin_patient_view,name='admin-patient'),
    path('admin-add-patient', views.admin_add_patient_view, name='admin-add-patient'),
    path('update-donor/<int:pk>', views.update_donor_view,name='update-donor'),
    path('delete-donor/<int:pk>', views.delete_donor_view,name='delete-donor'),
    path('admin-request', views.admin_request_view,name='admin-request'),
    path('update-patient/<int:pk>', views.update_patient_view,name='update-patient'),
    path('delete-patient/<int:pk>', views.delete_patient_view,name='delete-patient'),
    path('admin-donation', views.admin_donation_view,name='admin-donation'),
    path('approve-donation/<int:pk>', views.approve_donation_view,name='approve-donation'),
    path('reject-donation/<int:pk>', views.reject_donation_view,name='reject-donation'),
    path('admin-request-history', views.admin_request_history_view,name='admin-request-history'),
    path('update-approve-status/<int:pk>', views.update_approve_status_view,name='update-approve-status'),
    path('update-reject-status/<int:pk>', views.update_reject_status_view,name='update-reject-status'),
    path('chart-data', views.get_chart_data, name='chart-data'),
    path('export-report', views.export_report_view, name='export-report'),
    path('admin-audit-logs', views.admin_audit_logs_view, name='admin-audit-logs'),
    path('admin-appointments', views.admin_appointments_view, name='admin-appointments'),
    path('update-appointment-status/<int:pk>/<str:status>', views.update_appointment_status, name='update-appointment-status'),
   
]
