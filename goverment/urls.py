"""
URL configuration for goverment project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from home import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path("",views.home,name='home'),
    path('register/',views.register,name='register'),
    path('login_view/',views.login_view,name='login_view'),
    path('dashboard/',views.dashboard,name='dashboard'),
    path('logout/',views.logout_view,name='logout'),
    path('otp_verify/',views.otp_verify,name='otp_verify'),
    path('upload_document/',views.upload_document,name='upload_document'),
    path('my_documents/',views.my_documents,name='my_documents'),
    path('delete_document/<int:doc_id>/',views.delete_document,name='delete_document'),
    path('update_document/<int:doc_id>/',views.update_document,name='update_document'),
    path('activity_log/',views.activity_log,name='activity_log'),
    path('share/<int:doc_id>/',views.share_document,name='share_document'),
]+ static(settings.MEDIA_URL,document_root=settings.MEDIA_ROOT)
