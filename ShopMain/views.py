from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.views import TokenObtainPairView
from .models import Car, Extras
from .Serializers import SerRegister, SerCar, SerHome, SerDes, SerToken, SerExtras
from .Serializers import SerModel, SerType, SerGyarto
from .models import Model, Type, Gyarto, Extras, SiteSetting

@api_view(["GET"])
def view_home(request):
    cars = Car.objects.select_related("gyarto_id", "model_Id", "type_id")
    return Response(SerHome(cars, many=True, context={"request": request}).data)



@api_view(["GET","POST"])
@permission_classes([IsAuthenticated])
def view_des(request):

    #GET
    if request.method == "GET":
        cars = (
                Car.objects
                .select_related("gyarto_id", "model_Id", "type_id")
                .prefetch_related("extras")
            )
        ser = SerDes(cars, many=True, context={"request": request})
        return Response(ser.data)

    #POST
    elif request.method == "POST":
        ser = SerCar(data = request.data)
        if ser.is_valid():
            ser.save(owner=request.user)
            return Response(ser.data, status=201)
        return Response(ser.errors, status=400)

@api_view(["GET","PUT","DELETE"])
@permission_classes([IsAuthenticated])
def view_des_id(request, pk):
    try:
        car = (
            Car.objects
            .select_related("gyarto_id","model_Id","type_id")
            .prefetch_related("extras")
            .get(id=pk)
        )
    except Car.DoesNotExist:
        return Response(status=404)

    # LEKÉRÉS
    if request.method == "GET":
        ser = SerDes(car, context={"request": request})
        return Response(ser.data)

    # MÓDOSÍTÁS ÉS TÖRLÉS: csak staff vagy a feltöltő
    if not (request.user.is_staff or request.user.id == car.owner_id):
        return Response(
            {"detail": "Ehhez nincs jogosultságod: csak a feltöltő vagy staff módosíthatja és törölheti az autót."},
            status=403,
        )

    # UPDATE
    if request.method == "PUT":
        ser = SerCar(car, data=request.data)
        if ser.is_valid():
            ser.save()
            return Response(ser.data)
        return Response(ser.errors, status=400)

    # DELETE
    if request.method == "DELETE":
        car.delete()
        return Response(status=204)

class RegisterView(generics.CreateAPIView):
    serializer_class = SerRegister
    permission_classes = [AllowAny]

class LoginView(TokenObtainPairView):
    serializer_class = SerToken

@api_view(["GET"])
def extras(request):
    extras = Extras.objects.all()
    ser = SerExtras(extras, many=True)
    return Response(ser.data)

@api_view(["GET"])
def model(request):
    models = Model.objects.all()
    ser = SerModel(models, many=True)
    return Response(ser.data)

@api_view(["GET"])
def type(request):
    types = Type.objects.all()
    ser = SerType(types, many=True)
    return Response(ser.data)

@api_view(["GET"])
def gyarto(request):
    gyartos = Gyarto.objects.all()
    ser = SerGyarto(gyartos, many=True)
    return Response(ser.data)

@api_view(["GET", "PATCH"])
@permission_classes([AllowAny])
def site_theme_view(request):
    setting = SiteSetting.get_solo()

    if request.method == "PATCH":
        # Csak bejelentkezett admin (is_staff) módosíthatja
        if not request.user or not request.user.is_authenticated or not request.user.is_staff:
            return Response({"detail": "Admin jogosultság szükséges."}, status=403)

        mode = request.data.get("event_mode")
        valid_modes = {choice[0] for choice in SiteSetting.EVENT_CHOICES}
        if mode not in valid_modes:
            return Response({"detail": "Érvénytelen téma érték."}, status=400)

        setting.event_mode = mode
        setting.save()

    return Response({"event_mode": setting.event_mode})