
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from django.urls import path
from ShopMain import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('home/', views.view_home, name="HomePage"),
    path('des/', views.view_des, name="DescriptionName"),
    path('des/<int:pk>/', views.view_des_id),
    path('auth/login/', views.LoginView.as_view()),
    path('auth/refresh/', TokenRefreshView.as_view()),
    path('auth/register/', views.RegisterView.as_view()),
    path('auth/admin/login/', views.LoginView.as_view()),
    path('extras/', views.extras, name="Extras"),
    path('model/', views.model, name="Model"),
    path('type/', views.type, name="Type"),
    path('gyarto/', views.gyarto, name="Gyarto"),
    path("site-theme/", views.site_theme_view, name="SiteTheme"),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
