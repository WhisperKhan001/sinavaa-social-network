from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import Profile

class UserRegisterForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام کاربری'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'ایمیل'}))
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'پسورد'}))
    password2 = forms.CharField(label='Confirm Password', widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'تکرار پسورد'}))

    def clean_email(self):
        email = self.cleaned_data['email']
        user = User.objects.filter(email=email).exists()
        if user:
            raise ValidationError('🔸ایمیل از قبل وجود دارد!')
        return email

    def clean_username(self):
        username = self.cleaned_data['username']
        user = User.objects.filter(username=username).exists()
        if user:
            raise ValidationError('🔸نام کاربری از قبل وجود دارد!')
        return username

    def clean_password1(self):
        p1 = self.cleaned_data.get('password1')

        if len(p1) < 8:
            raise ValidationError('🔸رمز عبور باید حداقل ۸ کاراکتر باشد')

        if not any(char.isdigit() for char in p1):
            raise ValidationError('🔸رمز عبور باید شامل حداقل یک عدد باشد')

        if not any(char.isalpha() for char in p1):
            raise ValidationError('🔸رمز عبور باید شامل حروف باشد')

        return p1

    def clean(self):
        cd = super().clean()
        p1 = cd.get('password1')
        p2 = cd.get('password2')

        if p1 and p2 and p1 != p2:
            raise ValidationError('🔸پسوردها باید یکی باشند!')
        return cd

class UserLoginForm(forms.Form):
    username = forms.CharField(label='Username Or Email', widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'نام کاربری یا ایمیل'}))
    password = forms.CharField(label='Password', widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'پسورد'}))

class EditProfileForm(forms.ModelForm):
    email = forms.EmailField()

    class Meta:
        model = Profile
        fields = ['age', 'bio']
