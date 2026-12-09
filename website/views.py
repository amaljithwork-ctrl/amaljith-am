from django.contrib import messages
from django.core.paginator import Paginator

from django.http import FileResponse, HttpResponseNotFound
from django.shortcuts import get_object_or_404, redirect, render

from .emailing import send_contact_notification
from .forms import ContactForm
from .models import Certification, ContactMessage, ExperienceEntry, PortfolioProject, PortfolioSettings, Testimonial


def foundation(request, page_title="Home", slug=None):
    """Shared placeholder response until each page is approved for implementation."""
    return render(request, "pages/foundation.html", {"page_title": page_title})


def about(request):
    """Render the About page using only profile details confirmed in the brief."""
    skill_groups = [
        {"icon": "code", "title": "Application development", "items": ["Python", "Django"]},
        {"icon": "window", "title": "Frontend", "items": ["HTML", "CSS", "JavaScript", "Bootstrap"]},
        {"icon": "layers", "title": "Content platforms", "items": ["WordPress", "Theme customization"]},
        {"icon": "pen", "title": "Interface design", "items": ["Figma", "Responsive design"]},
    ]
    return render(
        request,
        "pages/about.html",
        {
            "skill_groups": skill_groups,
            "experience_entries": ExperienceEntry.objects.filter(is_published=True),
        },
    )


def projects(request):
    published_projects = PortfolioProject.objects.filter(is_published=True)
    categories = list(
        published_projects.exclude(category="").order_by("category").values_list("category", flat=True).distinct()
    )
    selected_category = request.GET.get("category", "")
    if selected_category not in categories:
        selected_category = ""
    if selected_category:
        published_projects = published_projects.filter(category=selected_category)

    page_obj = Paginator(published_projects, 6).get_page(request.GET.get("page"))
    return render(
        request,
        "pages/projects.html",
        {
            "project_candidates": page_obj.object_list,
            "page_obj": page_obj,
            "category_options": categories,
            "selected_category": selected_category,
        },
    )


def project_detail(request, slug):
    project = get_object_or_404(PortfolioProject, slug=slug, is_published=True)
    return render(request, "pages/project_detail.html", {"project": project})


def experience(request):
    """Render published work history and certifications."""
    return render(
        request,
        "pages/experience.html",
        {
            "experience_entries": ExperienceEntry.objects.filter(is_published=True),
            "certifications": Certification.objects.filter(is_published=True),
        },
    )


def services(request):
    """Render service areas based on the developer's confirmed profile."""
    service_items = [
        {
            "number": "01", "icon": "code", "title": "Python & Django development",
            "description": "Web applications built with Python and Django, shaped around the needs of the project.",
            "tags": ["Python", "Django", "Web applications"],
        },
        {
            "number": "02", "icon": "layers", "title": "WordPress websites",
            "description": "Responsive WordPress websites, with theme setup and customization for the content they need to present.",
            "tags": ["WordPress", "Responsive design", "Theme customization"],
        },
        {
            "number": "03", "icon": "flow", "title": "WhatsApp Business automation",
            "description": "WhatsApp Business automation to support practical customer communication and everyday workflows.",
            "tags": ["WhatsApp Business", "Automation"],
        },
        {
            "number": "04", "icon": "pen", "title": "UI design",
            "description": "Clear, responsive interface design using Figma and AI-assisted exploration, refined around structure, usability, and details across screen sizes.",
            "tags": ["UI design", "Figma", "Responsive layouts"],
        },
    ]
    return render(request, "pages/services.html", {"service_items": service_items})


def contact(request):
    """Store contact enquiries before attempting to send a Resend notification."""
    if request.method == "POST":
        form = ContactForm(request.POST)
        if form.is_valid():
            if form.cleaned_data["company_website"]:
                messages.success(request, "Thanks for getting in touch.")
                return redirect("website:contact")
            contact_message = ContactMessage.objects.create(
                full_name=form.cleaned_data["full_name"],
                email=form.cleaned_data["email"],
                phone=form.cleaned_data["phone"],
                service=form.cleaned_data["service"],
                message=form.cleaned_data["message"],
            )
            email_status, resend_id, email_error = send_contact_notification(contact_message)
            contact_message.email_status = email_status
            contact_message.resend_email_id = resend_id
            contact_message.email_error = email_error
            contact_message.save(update_fields=("email_status", "resend_email_id", "email_error"))
            messages.success(request, "Thanks — your message has been received. I’ll get back to you soon.")
            return redirect("website:contact")
    else:
        form = ContactForm()
    return render(request, "pages/contact.html", {"form": form})


def home(request):
    """Render the approved Home page using only confirmed portfolio details."""
    technologies = [
        {"name": "Python", "slug": "python", "logo_slug": "python", "brand_color": "3776AB"},
        {"name": "Django", "slug": "django", "logo_slug": "django", "brand_color": "092E20"},
        {"name": "HTML5", "slug": "html", "logo_slug": "html5", "brand_color": "E34F26"},
        {"name": "CSS3", "slug": "css", "logo_slug": "css", "brand_color": "1572B6"},
        {"name": "JavaScript", "slug": "javascript", "logo_slug": "javascript", "brand_color": "000000"},
        {"name": "Bootstrap", "slug": "bootstrap", "logo_slug": "bootstrap", "brand_color": "7952B3"},
        {"name": "WordPress", "slug": "wordpress", "logo_slug": "wordpress", "brand_color": "21759B"},
        {"name": "Figma", "slug": "figma", "logo_slug": "figma", "brand_color": "F24E1E"},
    ]
    services = [
        {
            "icon": "code",
            "title": "Django web applications",
            "description": "Python and Django development for practical, data-driven web experiences.",
        },
        {
            "icon": "layers",
            "title": "WordPress websites",
            "description": "Responsive WordPress builds, theme customization, and content-focused pages.",
        },
        {
            "icon": "pen",
            "title": "Frontend implementation",
            "description": "Turning interface ideas into responsive layouts with HTML, CSS, and JavaScript, using AI tools to support implementation and iteration.",
        },
    ]
    process_steps = [
        {"number": "01", "title": "Understand", "description": "Clarify the goal, audience, and practical requirements."},
        {"number": "02", "title": "Shape", "description": "Plan the structure and interface, using Figma and AI-assisted exploration to compare directions."},
        {"number": "03", "title": "Build", "description": "Develop the experience with AI tools where useful, then review the code and check it across screen sizes."},
        {"number": "04", "title": "Refine", "description": "Review details, improve usability, and prepare the result."},
    ]
    return render(
        request,
        "pages/home.html",
        {
            "technologies": technologies,
            "experience": ExperienceEntry.objects.filter(is_published=True).first(),
            "project_candidates": PortfolioProject.objects.filter(is_published=True, featured=True).order_by("display_order", "-created_at"),
            "testimonials": Testimonial.objects.filter(is_published=True),
            "resume_settings": PortfolioSettings.objects.filter(pk=1, resume_is_public=True).exclude(resume_file="").first(),
            "services": services,
            "process_steps": process_steps,
            "certifications": Certification.objects.filter(is_published=True),
        },
    )


def download_resume(request):
    """Deliver the currently published resume as a PDF attachment."""
    profile = PortfolioSettings.objects.filter(
        pk=1,
        resume_is_public=True
    ).exclude(resume_file="").first()

    if not profile or not profile.resume_file:
        return HttpResponseNotFound("Resume not available.")

    if not profile.resume_file.storage.exists(profile.resume_file.name):
        return HttpResponseNotFound("Resume file not found.")

    return FileResponse(
        profile.resume_file.open("rb"),
        as_attachment=True,
        filename="Amaljith-A-M-Resume.pdf",
        content_type="application/pdf",
    )
