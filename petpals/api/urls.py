from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from petpals.api.views.users_views import *
from petpals.api.views.pet_views import *
from petpals.api.views.document_views import *
from petpals.api.views.medical_record_view import *


urlpatterns = [
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("signup/", sign_up),
    path("signin/", sign_in),
    path("users/me/", handle_user),
    path("users/me/link-telegram/", handle_user_telegram),
    path("add_pet/", add_pet),
    path("get_genders/", get_genders),
    path("pets/", get_user_pets),
    path("pets/<int:id>/", handle_pet),
    path("pets/<int:id>/documents/", handle_pet_documents),
    path("documents/<int:id>/", handle_document),
    path("pets/<int:id>/medical_records/", handle_pet_med_records),
    path("medical_records/<int:id>/", handle_med_record),
    # path('pets/<int:id>/diet', pet_diet_view),
    # path('pets/<int:id>/health_conditions', pet_health_conditions_view),
]
