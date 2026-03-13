from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.utils import timezone
from .models import User, Doctor, Patient, TimeSlot, Appointment
from .calendar_api import create_google_calendar_event
import requests

def signup_view(request):
    if request.method == 'POST':
        role = request.POST.get('role')
        user = User.objects.create_user(
            username=request.POST.get('username'),
            email=request.POST.get('email'),
            password=request.POST.get('password')
        )
        if role == 'doctor':
            user.is_doctor = True
            Doctor.objects.create(user=user)
        else:
            user.is_patient = True
            Patient.objects.create(user=user)
        user.save()
        
        
        try:
            requests.post('http://localhost:3000/dev/send-email', json={
                'action': 'SIGNUP_WELCOME',
                'email': user.email
            }, timeout=2)
        except requests.exceptions.RequestException:
            print("Notice: Serverless offline is not running, email skipped.")
            
        login(request, user)
        return redirect('doctor_dashboard' if user.is_doctor else 'patient_dashboard')
    return render(request, 'signup.html')

def login_view(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        if user is not None:
            login(request, user)
            if user.is_doctor:
                return redirect('doctor_dashboard')
            return redirect('patient_dashboard')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def doctor_dashboard(request):
    if not request.user.is_doctor:
        return redirect('patient_dashboard')
        
    if request.method == 'POST':
        start = request.POST.get('start_time')
        end = request.POST.get('end_time')
        TimeSlot.objects.create(doctor=request.user.doctor, start_time=start, end_time=end)
        
    slots = TimeSlot.objects.filter(doctor=request.user.doctor).order_by('start_time')
    return render(request, 'doctor_dashboard.html', {'slots': slots})

@login_required
def patient_dashboard(request):
    if not request.user.is_patient:
        return redirect('doctor_dashboard')
        
    available_slots = TimeSlot.objects.filter(
        is_booked=False, 
        start_time__gt=timezone.now()
    ).order_by('start_time')
    
    return render(request, 'patient_dashboard.html', {'slots': available_slots})

@login_required
@transaction.atomic
def book_appointment(request, slot_id):
    if not request.user.is_patient:
        return redirect('doctor_dashboard')
        
    slot = get_object_or_404(TimeSlot.objects.select_for_update(), id=slot_id)
    
    if slot.is_booked:
        return render(request, 'patient_dashboard.html', {'error': 'Slot already booked!'})
        
    Appointment.objects.create(patient=request.user.patient, slot=slot)
    slot.is_booked = True
    slot.save()
    
    try:
        requests.post('http://localhost:3000/dev/send-email', json={
            'action': 'BOOKING_CONFIRMATION',
            'email': request.user.email,
            'doctor_name': slot.doctor.user.username,
            'start_time': slot.start_time.isoformat()
        }, timeout=2)
    except requests.exceptions.RequestException:
        print("Notice: Serverless offline is not running, email skipped.")
    
    create_google_calendar_event(request.user, slot.doctor.user, slot)
    
    return redirect('patient_dashboard')