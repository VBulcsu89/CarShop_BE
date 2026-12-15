from django.core.validators import MinLengthValidator,RegexValidator
from django.core.exceptions import ValidationError
from django.conf import settings

from django.db import models

class Gyarto(models.Model):

    gyarto = models.CharField(max_length=50)
    orszag = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.gyarto}"

class Model(models.Model):

    gyarto_Id = models.ForeignKey(Gyarto, on_delete=models.CASCADE, related_name="modellek")
    model = models.CharField(max_length=255)
    yrs_from = models.DateTimeField()
    yrs_til = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f'{self.model}' 

class Type(models.Model):

    Drive_METHOD_CHOICES = [
        (1, "Elsőkerék"),
        (2, "Hátsókerék"),
        (3, "Összkerék"),
    ]
    gearbox_CHOICES = [
        (1, "Manuális"),
        (2, "Automata"),
        (3, "Fél-automata"),
    ]

    model_Id = models.ForeignKey(Model, on_delete=models.CASCADE, related_name='Tipusa')
    eng_volume = models.CharField(max_length=255)
    type = models.CharField(max_length=255)
    drive_method = models.IntegerField(choices=Drive_METHOD_CHOICES)
    le = models.IntegerField()
    gearbox = models.IntegerField(choices=gearbox_CHOICES)

    def __str__(self):
        return f'{self.type}'

class Extras(models.Model):

    extra = models.CharField(default="Ide írj egy extrát", blank=True)
    extras = models.ManyToManyField("self")

    def __str__(self):
        return self.extra



class Car(models.Model):

    gyarto_id = models.ForeignKey(Gyarto, on_delete=models.CASCADE, related_name='gyarto_id')
    model_Id = models.ForeignKey(Model, on_delete=models.CASCADE, related_name='modell_id')
    type_id = models.ForeignKey(Type, on_delete=models.CASCADE, related_name='type_id')
    extras = models.ManyToManyField(Extras, blank=True)
    images = models.ImageField(upload_to="cars/%Y/%m/", null=True, blank=True)
    owner = models.ForeignKey(settings.AUTH_USER_MODEL,
                              on_delete=models.CASCADE,
                              null=True,
                              blank=True,
                              related_name='cars')

    vin_code = models.CharField(
        max_length=17,
        unique=True,
        validators=[
            MinLengthValidator(17),
            RegexValidator(r"^[A-HJ-NPR-Z0-9]{17}$")
        ])
    template_plate = models.CharField(
        max_length=8,
        unique=True,
        validators=[
            MinLengthValidator(8),
            RegexValidator("^[A-Z]{4}-\d{3}$")
        ]
    )
    colour = models.CharField(max_length=255, default="Vörös")
    prd_yr = models.IntegerField()
    registration_date = models.DateField()
    mileages_km = models.IntegerField()
    price_eur = models.IntegerField()
    notes = models.CharField(max_length=255)

    def clean(self):
        super().clean()
        if self.model_Id_id and self.gyarto_id_id:
            if self.model_Id.gyarto_Id_id != self.gyarto_id_id:
                raise ValidationError({"model_Id": "Ez a model nem ehhez a gyártóhoz tartozik"})
                
        if self.type_id_id and self.model_Id_id:
            if self.type_id.model_Id_id != self.model_Id_id:
                raise ValidationError({"type_id": "Ez a típus nem ehhez a modelhez tartozik"})

class SiteSetting(models.Model):
    EVENT_CHOICES = [
        ("auto", "Automatikus (időzített)"),
        ("none", "Alap kinézet"),
        ("christmas", "Karácsony / Tél"),
        ("halloween", "Halloween"),
        ("easter", "Húsvét"),
    ]
    event_mode = models.CharField(
        max_length=20, choices=EVENT_CHOICES, default="auto"
    )

    @classmethod
    def get_solo(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return f"Aktív esemény mód: {self.get_event_mode_display()}"
    