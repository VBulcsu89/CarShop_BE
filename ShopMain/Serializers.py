from .models import Gyarto, Model, Type, Car, Extras
from rest_framework.serializers import ModelSerializer
from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class SerGyarto(ModelSerializer):
    class Meta:
        model = Gyarto
        fields = '__all__'

class SerModel(ModelSerializer):
    class Meta:
        model = Model
        fields = '__all__'

class SerType(ModelSerializer):
    class Meta:
        model = Type
        fields = '__all__'

class SerCar(ModelSerializer):
    class Meta:
        model = Car
        fields = '__all__'
        read_only_fields = ['owner']

    def validate(self, attrs):
        gyarto = attrs.get("gyarto_id", getattr(self.instance, "gyarto_id", None))
        model = attrs.get("model_Id", getattr(self.instance, "model_Id", None))
        tipus = attrs.get("type_id", getattr(self.instance, "type_id", None))

        errors = {}
        if gyarto and model and model.gyarto_Id_id != gyarto.id:
            errors["model_Id"] = f"A(z) {model} nem a(z) {gyarto} gyártó modellje."
        if model and tipus and tipus.model_Id_id != model.id:
            errors["type_id"] = f"A(z) {tipus} típus nem tartozik a {model} modellhez."

        if errors:
            raise serializers.ValidationError(errors)
        return attrs

class SerExtras(ModelSerializer):
    class Meta:
        model = Extras
        fields = '__all__'



class SerHome(serializers.ModelSerializer):
    gyarto = serializers.CharField(source="gyarto_id.gyarto", read_only=True)
    model = serializers.CharField(source="model_Id.model", read_only=True)
    eng_volume = serializers.CharField(source="type_id.eng_volume", read_only=True)
    type = serializers.CharField(source="type_id.type", read_only=True)
    drive_method = serializers.IntegerField(source="type_id.drive_method", read_only=True)
    le = serializers.IntegerField(source="type_id.le", read_only=True)
    gearbox = serializers.IntegerField(source="type_id.gearbox", read_only=True)
    can_delete = serializers.SerializerMethodField()

    class Meta:
        model = Car
        fields = ["id", "gyarto", "model", "eng_volume", "type",
                  "drive_method", "le", "gearbox",
                  "colour", "registration_date", "price_eur", "images",
                  "mileages_km", "can_delete"]

    def get_can_delete(self, obj):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        return bool(
            user
            and user.is_authenticated
            and (user.is_staff or obj.owner_id == user.id)
        )

class SerDes(SerHome):
    extras = SerExtras(many=True, read_only=True)
    owner = serializers.CharField(source="owner.username", read_only=True, allow_null=True)

    class Meta:
        model = Car
        fields = SerHome.Meta.fields + ["vin_code", "template_plate", "extras", "owner"]

    def get_can_delete(self, obj):
        request = self.context.get("request")
        user = getattr(request, "user", None)
        return bool(
            user
            and user.is_authenticated
            and (user.is_staff or obj.owner_id == user.id)
        )




User = get_user_model()

class SerRegister(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    passwordAgain = serializers.CharField(write_only=True)

    class Meta:
        model= User
        fields = ['username','email','password','passwordAgain']

    def validate(self, attrs):
        if attrs["password"] == attrs["passwordAgain"]:
            attrs.pop("passwordAgain")
            return attrs
        else:
            raise serializers.ValidationError({"passwordAgain": "A két jelszó nem egyezik."})

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)

class SerToken(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["username"] = user.username
        token["is_staff"] = user.is_staff
        token["is_superuser"] = user.is_superuser
        return token