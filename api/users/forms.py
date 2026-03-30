from django import forms
from .models import User


# ─── Registration Form ────────────────────────────────────────────────────────
class RegisterForm(forms.Form):
    user_name  = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={'placeholder': 'johndoe', 'autocomplete': 'username'}),
        label='Username',
    )
    user_email = forms.EmailField(
        widget=forms.EmailInput(attrs={'placeholder': 'john@example.com', 'autocomplete': 'email'}),
        label='Email Address',
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Min. 8 characters', 'autocomplete': 'new-password'}),
        label='Password',
        min_length=8,
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Repeat password', 'autocomplete': 'new-password'}),
        label='Confirm Password',
    )

    def clean_user_name(self):
        name = self.cleaned_data['user_name'].strip()
        if User.objects.filter(user_name__iexact=name).exists():
            raise forms.ValidationError('This username is already taken.')
        return name

    def clean_user_email(self):
        email = self.cleaned_data['user_email'].strip().lower()
        if User.objects.filter(user_email__iexact=email).exists():
            raise forms.ValidationError('An account with this email already exists.')
        return email

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        return cleaned


# ─── Login Form ───────────────────────────────────────────────────────────────
class LoginForm(forms.Form):
    user_name = forms.CharField(
        max_length=255,
        widget=forms.TextInput(attrs={'placeholder': 'Enter your username', 'autocomplete': 'username'}),
        label='Username',
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password', 'autocomplete': 'current-password'}),
        label='Password',
    )