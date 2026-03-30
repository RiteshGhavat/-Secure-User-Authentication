from django.contrib import admin
from django.urls import path
from users import views

urlpatterns = [
    path('admin/', admin.site.urls),

    # ── Auth routes ──────────────────────────────────────────
    path('register/',  views.register_view,  name='register'),
    path('login/',     views.login_view,     name='login'),
    path('logout/',    views.logout_view,    name='logout'),

    # ── Protected routes ─────────────────────────────────────
    path('dashboard/', views.dashboard_view, name='dashboard'),

    # ── Root redirect ────────────────────────────────────────
    path('', views.root_redirect, name='root'),
]