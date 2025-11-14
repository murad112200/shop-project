from django.contrib.auth.models import User
from django import forms
from .models import Profile



class UserAuthentacitonForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username','email','password']



# Login form (if needed for better validation)
class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)




class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['picture']






