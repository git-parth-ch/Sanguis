from django.shortcuts import render,redirect,reverse
from . import forms,models
from django.db.models import Sum,Q
from django.contrib.auth.models import Group
from django.http import HttpResponseRedirect
from django.contrib.auth.decorators import login_required,user_passes_test
from django.conf import settings
from datetime import date, timedelta
from django.core.mail import send_mail
from django.contrib.auth.models import User
from django.db import transaction
from donor import models as dmodels
from patient import models as pmodels
from donor import forms as dforms
from patient import forms as pforms
from datetime import date, datetime, timedelta

# --- CONSTANTS ---
COMPATIBILITY = {
    'A+': ['A+', 'A-', 'O+', 'O-'],
    'A-': ['A-', 'O-'],
    'B+': ['B+', 'B-', 'O+', 'O-'],
    'B-': ['B-', 'O-'],
    'AB+': ['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-'],
    'AB-': ['A-', 'B-', 'AB-', 'O-'],
    'O+': ['O+', 'O-'],
    'O-': ['O-'],
}

def log_action(user, action, table, record_id, desc):
    models.AuditLog.objects.create(
        action_by=user, action_type=action, 
        table_name=table, record_id=record_id, 
        description=desc
    )


def home_view(request):
    x=models.Stock.objects.all()
    print(x)
    if len(x)==0:
        blood1=models.Stock()
        blood1.bloodgroup="A+"
        blood1.save()

        blood2=models.Stock()
        blood2.bloodgroup="A-"
        blood2.save()

        blood3=models.Stock()
        blood3.bloodgroup="B+"
        blood3.save()        

        blood4=models.Stock()
        blood4.bloodgroup="B-"
        blood4.save()

        blood5=models.Stock()
        blood5.bloodgroup="AB+"
        blood5.save()

        blood6=models.Stock()
        blood6.bloodgroup="AB-"
        blood6.save()

        blood7=models.Stock()
        blood7.bloodgroup="O+"
        blood7.save()

        blood8=models.Stock()
        blood8.bloodgroup="O-"
        blood8.save()

    if request.user.is_authenticated:
        return HttpResponseRedirect('afterlogin')  
    return render(request,'blood/index.html')

def is_donor(user):
    return user.groups.filter(name='DONOR').exists()

def is_patient(user):
    return user.groups.filter(name='PATIENT').exists()


def afterlogin_view(request):
    if is_donor(request.user):      
        return redirect('donor/donor-dashboard')
                
    elif is_patient(request.user):
        return redirect('patient/patient-dashboard')
    else:
        return redirect('admin-dashboard')

@login_required(login_url='adminlogin')
def admin_dashboard_view(request):
    totalunit=models.Stock.objects.aggregate(Sum('unit'))
    dict={

        'A1':models.Stock.objects.get(bloodgroup="A+"),
        'A2':models.Stock.objects.get(bloodgroup="A-"),
        'B1':models.Stock.objects.get(bloodgroup="B+"),
        'B2':models.Stock.objects.get(bloodgroup="B-"),
        'AB1':models.Stock.objects.get(bloodgroup="AB+"),
        'AB2':models.Stock.objects.get(bloodgroup="AB-"),
        'O1':models.Stock.objects.get(bloodgroup="O+"),
        'O2':models.Stock.objects.get(bloodgroup="O-"),
        'totaldonors':dmodels.Donor.objects.all().count(),
        'totalbloodunit':totalunit['unit__sum'],
        'totalrequest':models.BloodRequest.objects.all().count(),
        'totalapprovedrequest':models.BloodRequest.objects.all().filter(status='Approved').count()
    }
    return render(request,'blood/admin_dashboard.html',context=dict)

@login_required(login_url='adminlogin')
def admin_blood_view(request):
    dict={
        'bloodForm':forms.BloodForm(),
        'A1':models.Stock.objects.get(bloodgroup="A+"),
        'A2':models.Stock.objects.get(bloodgroup="A-"),
        'B1':models.Stock.objects.get(bloodgroup="B+"),
        'B2':models.Stock.objects.get(bloodgroup="B-"),
        'AB1':models.Stock.objects.get(bloodgroup="AB+"),
        'AB2':models.Stock.objects.get(bloodgroup="AB-"),
        'O1':models.Stock.objects.get(bloodgroup="O+"),
        'O2':models.Stock.objects.get(bloodgroup="O-"),
    }
    if request.method=='POST':
        bloodForm=forms.BloodForm(request.POST)
        if bloodForm.is_valid() :        
            bloodgroup=bloodForm.cleaned_data['bloodgroup']
            with transaction.atomic():
                stock=models.Stock.objects.select_for_update().get(bloodgroup=bloodgroup)
                old_unit = stock.unit
                stock.unit=bloodForm.cleaned_data['unit']
                stock.save()
                log_action(request.user, 'STOCK_UPDATE', 'Stock', stock.id, 
                           f"Manually updated {bloodgroup} stock from {old_unit} to {stock.unit}")
        return HttpResponseRedirect('admin-blood')
    return render(request,'blood/admin_blood.html',context=dict)


@login_required(login_url='adminlogin')
def admin_donor_view(request):
    donors=dmodels.Donor.objects.all()
    return render(request,'blood/admin_donor.html',{'donors':donors})

@login_required(login_url='adminlogin')
def admin_add_donor_view(request):
    userForm=dforms.DonorUserForm()
    donorForm=dforms.DonorForm()
    if request.method=='POST':
        userForm=dforms.DonorUserForm(request.POST)
        donorForm=dforms.DonorForm(request.POST,request.FILES)
        if userForm.is_valid() and donorForm.is_valid():
            user=userForm.save()
            user.set_password(user.password)
            user.save()
            donor=donorForm.save(commit=False)
            donor.user=user
            donor.bloodgroup=donorForm.cleaned_data['bloodgroup']
            donor.save()
            my_donor_group = Group.objects.get_or_create(name='DONOR')
            my_donor_group[0].user_set.add(user)
            log_action(request.user, 'ADMIN_ADD_DONOR', 'Donor', donor.id, f"Admin manually registered donor {user.username}")
            return HttpResponseRedirect('admin-donor')
    return render(request,'blood/admin_add_donor.html',{'userForm':userForm,'donorForm':donorForm})

@login_required(login_url='adminlogin')
def update_donor_view(request,pk):
    donor=dmodels.Donor.objects.get(id=pk)
    user=dmodels.User.objects.get(id=donor.user_id)
    userForm=dforms.DonorUserForm(instance=user)
    donorForm=dforms.DonorForm(request.FILES,instance=donor)
    mydict={'userForm':userForm,'donorForm':donorForm}
    if request.method=='POST':
        userForm=dforms.DonorUserForm(request.POST,instance=user)
        donorForm=dforms.DonorForm(request.POST,request.FILES,instance=donor)
        if userForm.is_valid() and donorForm.is_valid():
            with transaction.atomic():
                user=userForm.save()
                user.set_password(user.password)
                user.save()
                donor=donorForm.save(commit=False)
                donor.user=user
                donor.bloodgroup=donorForm.cleaned_data['bloodgroup']
                donor.save()
            return redirect('admin-donor')
    return render(request,'blood/update_donor.html',context=mydict)


@login_required(login_url='adminlogin')
def delete_donor_view(request,pk):
    with transaction.atomic():
        donor=dmodels.Donor.objects.get(id=pk)
        user=User.objects.get(id=donor.user_id)
        user.delete()
        donor.delete()
    return HttpResponseRedirect('/admin-donor')

@login_required(login_url='adminlogin')
def admin_patient_view(request):
    patients=pmodels.Patient.objects.all()
    return render(request,'blood/admin_patient.html',{'patients':patients})

@login_required(login_url='adminlogin')
def admin_add_patient_view(request):
    userForm=pforms.PatientUserForm()
    patientForm=pforms.PatientForm()
    if request.method=='POST':
        userForm=pforms.PatientUserForm(request.POST)
        patientForm=pforms.PatientForm(request.POST,request.FILES)
        if userForm.is_valid() and patientForm.is_valid():
            user=userForm.save()
            user.set_password(user.password)
            user.save()
            patient=patientForm.save(commit=False)
            patient.user=user
            patient.bloodgroup=patientForm.cleaned_data['bloodgroup']
            patient.save()
            my_patient_group = Group.objects.get_or_create(name='PATIENT')
            my_patient_group[0].user_set.add(user)
            log_action(request.user, 'ADMIN_ADD_PATIENT', 'Patient', patient.id, f"Admin manually registered patient {user.username}")
            return HttpResponseRedirect('admin-patient')
    return render(request,'blood/admin_add_patient.html',{'userForm':userForm,'patientForm':patientForm})


@login_required(login_url='adminlogin')
def update_patient_view(request,pk):
    patient=pmodels.Patient.objects.get(id=pk)
    user=pmodels.User.objects.get(id=patient.user_id)
    userForm=pforms.PatientUserForm(instance=user)
    patientForm=pforms.PatientForm(request.FILES,instance=patient)
    mydict={'userForm':userForm,'patientForm':patientForm}
    if request.method=='POST':
        userForm=pforms.PatientUserForm(request.POST,instance=user)
        patientForm=pforms.PatientForm(request.POST,request.FILES,instance=patient)
        if userForm.is_valid() and patientForm.is_valid():
            with transaction.atomic():
                user=userForm.save()
                user.set_password(user.password)
                user.save()
                patient=patientForm.save(commit=False)
                patient.user=user
                patient.bloodgroup=patientForm.cleaned_data['bloodgroup']
                patient.save()
            return redirect('admin-patient')
    return render(request,'blood/update_patient.html',context=mydict)


@login_required(login_url='adminlogin')
def delete_patient_view(request,pk):
    with transaction.atomic():
        patient=pmodels.Patient.objects.get(id=pk)
        user=User.objects.get(id=patient.user_id)
        user.delete()
        patient.delete()
    return HttpResponseRedirect('/admin-patient')

@login_required(login_url='adminlogin')
def admin_request_view(request):
    requests=models.BloodRequest.objects.all().filter(status='Pending')
    return render(request,'blood/admin_request.html',{'requests':requests})

@login_required(login_url='adminlogin')
def admin_request_history_view(request):
    requests=models.BloodRequest.objects.all().exclude(status='Pending')
    return render(request,'blood/admin_request_history.html',{'requests':requests})

@login_required(login_url='adminlogin')
def admin_donation_view(request):
    donations=dmodels.BloodDonate.objects.all()
    return render(request,'blood/admin_donation.html',{'donations':donations})

@login_required(login_url='adminlogin')
def update_approve_status_view(request,pk):
    message=None
    with transaction.atomic():
        req=models.BloodRequest.objects.select_for_update().get(id=pk)
        target_group = req.bloodgroup
        unit_needed = req.unit
        
        # Check compatible groups in order
        compatible_groups = COMPATIBILITY.get(target_group, [target_group])
        approved_with = None
        
        for bg in compatible_groups:
            stock = models.Stock.objects.select_for_update().get(bloodgroup=bg)
            if stock.unit >= unit_needed:
                stock.unit -= unit_needed
                stock.save()
                approved_with = bg
                break
        
        if approved_with:
            req.status = "Approved"
            req.save()
            log_action(request.user, 'REQUEST_APPROVE', 'BloodRequest', req.id, 
                       f"Approved {unit_needed}ml for {req.patient_name}. Fulfilled using {approved_with}")
            
            # Remove from StockUnits (simplification: assume 1 unit = 450ml approx, 
            # or just log it. For now, we'll just log the fulfillment)
            # In a real system, we'd delete specific StockUnit records here.
        else:
            message = f"Stock Does Not Have Enough Compatible Blood ({', '.join(compatible_groups)}) to Approve This Request."

    requests=models.BloodRequest.objects.all().filter(status='Pending')
    return render(request,'blood/admin_request.html',{'requests':requests,'message':message})

@login_required(login_url='adminlogin')
def update_reject_status_view(request,pk):
    req=models.BloodRequest.objects.get(id=pk)
    req.status="Rejected"
    req.save()
    return HttpResponseRedirect('/admin-request')

@login_required(login_url='adminlogin')
def approve_donation_view(request,pk):
    with transaction.atomic():
        donation=dmodels.BloodDonate.objects.select_for_update().get(id=pk)
        bg = donation.bloodgroup
        units = donation.unit

        stock=models.Stock.objects.select_for_update().get(bloodgroup=bg)
        stock.unit += units
        stock.save()

        donation.status='Approved'
        donation.save()
        
        # Create individual StockUnits for expiry tracking (35 days shelf life)
        # Assuming donation.unit is ml, we treat it as one batch/unit for simplicity here
        expiry = date.today() + timedelta(days=35)
        models.StockUnit.objects.create(
            bloodgroup=bg, unit=units, 
            expiry_date=expiry, donor=donation.donor
        )
        
        log_action(request.user, 'DONATION_APPROVE', 'BloodDonate', donation.id, 
                   f"Approved {units}ml {bg} donation from {donation.donor.get_name}. Expiry: {expiry}")
        
    return HttpResponseRedirect('/admin-donation')

@login_required(login_url='adminlogin')
def admin_audit_logs_view(request):
    logs = models.AuditLog.objects.all().order_by('-timestamp')
    return render(request, 'blood/admin_audit_logs.html', {'logs': logs})

@login_required(login_url='adminlogin')
def admin_appointments_view(request):
    appointments = dmodels.Appointment.objects.all().order_by('-appointment_date', '-appointment_time')
    return render(request, 'blood/admin_appointments.html', {'appointments': appointments})

@login_required(login_url='adminlogin')
def update_appointment_status(request, pk, status):
    appointment = dmodels.Appointment.objects.get(id=pk)
    appointment.status = status
    appointment.save()
    log_action(request.user, 'APPOINTMENT_UPDATE', 'Appointment', appointment.id, 
               f"Updated appointment for {appointment.donor.get_name} to {status}")
    return HttpResponseRedirect('/admin-appointments')

@login_required(login_url='adminlogin')
def get_chart_data(request):
    """Endpoint for dashboard charts"""
    from django.http import JsonResponse
    stock_data = models.Stock.objects.all().order_by('bloodgroup')
    labels = [s.bloodgroup for s in stock_data]
    values = [s.unit for s in stock_data]
    
    # Recent donations vs requests
    donations = dmodels.BloodDonate.objects.filter(status='Approved').count()
    requests = models.BloodRequest.objects.filter(status='Approved').count()
    
    return JsonResponse({
        'stock': {'labels': labels, 'values': values},
        'activity': {'labels': ['Donations', 'Requests'], 'values': [donations, requests]}
    })

@login_required(login_url='adminlogin')
def export_report_view(request):
    """Generates a CSV report of the current blood bank status"""
    import csv
    from django.http import HttpResponse
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="sanguis_report.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['--- BLOOD STOCK REPORT ---'])
    writer.writerow(['Blood Group', 'Units Available (ml)'])
    for s in models.Stock.objects.all().order_by('bloodgroup'):
        writer.writerow([s.bloodgroup, s.unit])
    
    writer.writerow([])
    writer.writerow(['--- RECENT AUDIT LOGS ---'])
    writer.writerow(['Timestamp', 'User', 'Action', 'Description'])
    for log in models.AuditLog.objects.all().order_by('-timestamp')[:50]:
        writer.writerow([log.timestamp, log.action_by.username if log.action_by else 'System', log.action_type, log.description])
        
    return response



@login_required(login_url='adminlogin')
def reject_donation_view(request,pk):
    donation=dmodels.BloodDonate.objects.get(id=pk)
    donation.status='Rejected'
    donation.save()
    return HttpResponseRedirect('/admin-donation')