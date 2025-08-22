from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from django.conf import settings

class ClientIDAuthentication(BaseAuthentication):
    def authenticate(self, request):
        client_id = request.headers.get("Client-ID")
        client_secret = request.headers.get("Client-Secret")

        # Define valid client credentials (You may store them in DB instead)
        VALID_CLIENT_ID = settings.CLIENT_ID.strip()
        VALID_CLIENT_SECRET = settings.CLIENT_SECRET.strip()

        if not client_id or not client_secret:
            raise AuthenticationFailed("Missing Client-ID or Client-Secret")

        if client_id != VALID_CLIENT_ID or client_secret != VALID_CLIENT_SECRET:
            raise AuthenticationFailed("Invalid Client-ID or Client-Secret")

        return (None, None)  # No user object since this is API-based auth