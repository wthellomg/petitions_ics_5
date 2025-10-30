# petitions/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Petition, Signature


class UserPetitionForm(forms.ModelForm):
    class Meta:
        model = Petition
        fields = ["title", "text"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Short, clear title"}),
            "text": forms.Textarea(attrs={"rows": 6, "placeholder": "Describe your petition..."}),
        }

    def clean_title(self):
        t = self.cleaned_data["title"].strip()
        if len(t) < 2:
            raise forms.ValidationError("Title must be at least 2 characters long.")
        return t


class AdminPetitionForm(forms.ModelForm):
    class Meta:
        model = Petition
        fields = ["title", "text", "status"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Short, clear title"}),
            "text": forms.Textarea(attrs={"rows": 6, "placeholder": "Describe your petition..."}),
        }


class SignatureForm(forms.ModelForm):
    class Meta:
        model = Signature
        fields = ["comment"]
        widgets = {"comment": forms.Textarea(attrs={"rows": 3, "placeholder": "Optional comment"})}


class SignupForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
