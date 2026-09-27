from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from django.db.models import Q
import re

class EmailOrPhoneBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        User = get_user_model()
        if username is None:
            username = kwargs.get(User.USERNAME_FIELD)
        
        if not username:
            return None

        clean_val = username.strip()
        
        # Если это телефон, нормализуем к формату с 7
        if '@' not in clean_val:
            digits = re.sub(r'\D', '', clean_val)
            if len(digits) == 11 and (digits.startswith('7') or digits.startswith('8')):
                clean_val = '7' + digits[1:]

        try:
            user = User.objects.get(
                Q(email__iexact=clean_val) | 
                Q(username__iexact=clean_val) |
                Q(username__iexact=re.sub(r'\D', '', username))
            )
        except User.DoesNotExist:
            return None
        except User.MultipleObjectsReturned:
            user = User.objects.filter(
                Q(email__iexact=clean_val) | 
                Q(username__iexact=clean_val)
            ).first()

        if user and user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None