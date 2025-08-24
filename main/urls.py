from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('auth/', views.auth_view, name='auth'),
    path('logout/', views.logout_view, name='logout'),
    path("api/chat", views.api_chat, name="api_chat"),
    path("api/conversation/<uuid:conv_id>/", views.get_conversation, name="get_conversation"),
    path('api/dashboard/', views.patient_dashboard, name='patient_dashboard'),
    path("api/doctors/", views.get_doctors, name="get_doctors"),
    path("api/chat_with_doctor/", views.chat_with_doctor, name="chat_with_doctor"),
    path("api/doctor/conversation/<int:user_id>/", views.doctor_conversation_with_user),
    path("api/doctor/conversations/", views.doctor_conversation_list),

]   
