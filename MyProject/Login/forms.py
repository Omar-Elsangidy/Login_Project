from django import forms
from .models import account
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import User

class RegistrationForm(forms.Form):
    name = forms.CharField(max_length=100)
    email = forms.EmailField(widget=forms.EmailInput)
    password = forms.CharField(widget=forms.PasswordInput)
    password_check= forms.CharField(widget=forms.PasswordInput, label="Confirm your password")

    class Meta:
        model = User
        fields = ['name', 'email', 'password', 'password_check']
    def clean(self):
            cleaned_data = super().clean()
            name = cleaned_data.get('name')
            email = cleaned_data.get('email')
            if account.objects.filter(Email=email).exists():
                raise forms.ValidationError("hey fatass thats already in the db")
            password = cleaned_data.get('password')
            password_check = cleaned_data.get('password_check')
            if password != password_check:
                raise forms.ValidationError("Passwords do not match")
            return cleaned_data

#     def register(self):
#         if not self.is_valid():
#             forms.ValidationError("Cannot register with invalid form data")
#             return
#         if account.objects.filter(Email=self.cleaned_data['email']).exists():
#              forms.ValidationError("This email is already registered.")
#              return
#         acc = account(Username = self.cleaned_data['name'], Email = self.cleaned_data['email'], Password=make_password(self.cleaned_data['password']), status="user")
#         acc.save()
#         return acc
# class LoginForm(forms.Form):
#     email = forms.EmailField()
#     password = forms.CharField(max_length=20, widget=forms.PasswordInput)
    
#     def login(self):
#         if not self.is_valid():
#             raise ValueError("Cannot login with invalid form data")
#         email = self.cleaned_data['email']
#         password = self.cleaned_data['password']

#         try:
#             user = account.objects.get(Email=email)
#         except:
#             raise ValueError("Email not registered")
        
#         if not check_password(password, user.Password):
#             raise ValueError("Password is incorrect")
        
#         return user