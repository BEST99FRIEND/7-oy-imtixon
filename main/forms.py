from django import forms

from .models import BlogPost, CarModel, ContactMessage


class ContactMessageForm(forms.ModelForm):
    honeypot = forms.CharField(required=False, widget=forms.HiddenInput)

    class Meta:
        model = ContactMessage
        fields = ('name', 'phone', 'email', 'message')
        widgets = {
            'name': forms.TextInput(attrs={'class': 'mail_text', 'placeholder': 'Name'}),
            'phone': forms.TextInput(attrs={'class': 'mail_text', 'placeholder': 'Phone Number'}),
            'email': forms.EmailInput(attrs={'class': 'mail_text', 'placeholder': 'Email'}),
            'message': forms.Textarea(
                attrs={'class': 'massage-bt', 'placeholder': 'Message', 'rows': 5}
            ),
        }

    def clean_honeypot(self):
        value = self.cleaned_data.get('honeypot')
        if value:
            raise forms.ValidationError('Spam detected.')
        return value


class CarModelForm(forms.ModelForm):
    class Meta:
        model = CarModel
        fields = ('category', 'title', 'short_description', 'description', 'price', 'image', 'is_featured')
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'short_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 6}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'is_featured': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class BlogPostForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = ('title', 'excerpt', 'content', 'image', 'published_at', 'is_published')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'excerpt': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 8}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'published_at': forms.DateTimeInput(
                attrs={'class': 'form-control', 'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
            'is_published': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.published_at:
            self.initial['published_at'] = self.instance.published_at.strftime('%Y-%m-%dT%H:%M')
