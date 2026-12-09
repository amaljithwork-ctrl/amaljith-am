from django import forms


SERVICE_CHOICES = (
    ("", "Choose a service"),
    ("Python & Django development", "Python & Django development"),
    ("WordPress website", "WordPress website"),
    ("WhatsApp Business automation", "WhatsApp Business automation"),
    ("UI design", "UI design"),
    ("Something else", "Something else"),
)


class ContactForm(forms.Form):
    full_name = forms.CharField(
        label="Full name", max_length=150,
        widget=forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Your name"}),
    )
    email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "you@example.com"}),
    )
    phone = forms.CharField(
        label="Phone number", max_length=40, required=False,
        widget=forms.TelInput(attrs={"autocomplete": "tel", "placeholder": "Optional"}),
    )
    service = forms.ChoiceField(label="Service you’re interested in", choices=SERVICE_CHOICES, required=False)
    message = forms.CharField(
        label="Your message", max_length=5000,
        widget=forms.Textarea(attrs={"rows": 5, "placeholder": "Tell me a little about your project..."}),
    )
    # A visually hidden text field is more useful as a honeypot than type=hidden:
    # simple bots often skip hidden inputs but fill every text input they find.
    company_website = forms.CharField(
        required=False,
        label="Leave this field empty",
        widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off", "aria-hidden": "true"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "contact-control")

    def clean_full_name(self):
        value = " ".join(self.cleaned_data["full_name"].split())
        if len(value) < 2:
            raise forms.ValidationError("Enter your name.")
        return value

    def clean_company_website(self):
        return self.cleaned_data.get("company_website", "").strip()
