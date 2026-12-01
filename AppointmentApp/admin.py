
from django.contrib import admin
from .models import Appointment


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):

    list_display = (
        'doctor',
        'patient',
        'appointment_date',
        'status',
        'duration_minutes',
    )

    list_filter = ('status', 'doctor')

    search_fields = (
        'doctor__last_name',
        'patient__last_name',
    )

    ordering = ('appointment_date',)
