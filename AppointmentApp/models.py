
from django.db import models
from django.core.validators import FileExtensionValidator
from django.core.exceptions import ValidationError
from django.utils import timezone


class Status(models.TextChoices):
    PENDING = 'PENDING', 'En attente'
    CONFIRMED = 'CONFIRMED', 'Confirmé'
    CANCELLED = 'CANCELLED', 'Annulé'


class Appointment(models.Model):

    reason = models.TextField()

    prescription = models.FileField(
        upload_to='prescriptions/',
        blank=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=['pdf']
            )
        ]
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    duration_minutes = models.PositiveIntegerField(default=30)

    appointment_date = models.DateTimeField()

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    doctor = models.ForeignKey(
        'AccountApp.Doctor',
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    patient = models.ForeignKey(
        'AccountApp.Patient',
        on_delete=models.CASCADE,
        related_name='appointments'
    )

    def clean(self):
        super().clean()

        if self.appointment_date:
            if self.pk is None or self._state.adding:
                if self.appointment_date <= timezone.now():
                    raise ValidationError({
                        'appointment_date':
                        "Le rendez-vous doit être dans le futur."
                    })
            else:
                old_date = type(self).objects.filter(
                    pk=self.pk
                ).values_list(
                    'appointment_date', flat=True
                ).first()

                if old_date != self.appointment_date:
                    if self.appointment_date <= timezone.now():
                        raise ValidationError({
                            'appointment_date':
                            "La nouvelle date doit être dans le futur."
                        })

    class Meta:
        verbose_name = "Rendez-vous"
        verbose_name_plural = "Rendez-vous"

        ordering = ['appointment_date']

        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'appointment_date'],
                name='unique_doctor_appointment_date'
            )
        ]

    def __str__(self):
        return f"{self.doctor} - {self.patient} - {self.appointment_date}"
