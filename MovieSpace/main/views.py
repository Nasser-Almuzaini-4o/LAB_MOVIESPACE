from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Avg, Count
from django.http import HttpResponseRedirect
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme

from actors.models import Actor
from movies.models import Movie, Review

from .forms import EmailAuthenticationForm, RegistrationForm


def home(request):
    movies = Movie.objects.prefetch_related("movie_categories").annotate(
        average_review_score=Avg("reviews__score")
    )[:4]
    actors = Actor.objects.annotate(
        movie_count=Count("movies", distinct=True)
    ).order_by("-movie_count", "name")[:6]
    latest_reviews = Review.objects.select_related("movie", "author")[:5]
    return render(
        request,
        "main/home.html",
        {"movies": movies, "actors": actors, "latest_reviews": latest_reviews},
    )


def toggle_theme(request):
    if request.method != "POST":
        return redirect("home")
    theme = "light" if request.COOKIES.get("theme", "dark") == "dark" else "dark"
    next_url = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        next_url = reverse("home")
    response = HttpResponseRedirect(next_url)
    response.set_cookie(
        "theme",
        theme,
        max_age=60 * 60 * 24 * 365,
        httponly=True,
        samesite="Lax",
        secure=request.is_secure(),
    )
    return response


def signup(request):
    if request.user.is_authenticated:
        return redirect("home")

    next_url = request.POST.get("next") or request.GET.get("next", "")
    form = RegistrationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        auth_login(
            request,
            user,
            backend="django.contrib.auth.backends.ModelBackend",
        )
        messages.success(request, "Your account has been created. You are now signed in.")
        if not url_has_allowed_host_and_scheme(
            next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            next_url = reverse("home")
        return HttpResponseRedirect(next_url)

    return render(
        request,
        "main/auth_form.html",
        {
            "form": form,
            "page_title": "Create your account",
            "submit_label": "Create account",
            "alternate_prompt": "Already have an account?",
            "alternate_url": reverse("login"),
            "alternate_label": "Log in",
            "next_url": next_url,
        },
    )


class EmailLoginView(LoginView):
    authentication_form = EmailAuthenticationForm
    template_name = "main/auth_form.html"
    redirect_authenticated_user = True

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            {
                "page_title": "Welcome back",
                "submit_label": "Log in",
                "alternate_prompt": "New to MovieSpace?",
                "alternate_url": reverse("signup"),
                "alternate_label": "Create an account",
                "next_url": self.get_redirect_url(),
            }
        )
        return context

    def form_valid(self, form):
        messages.success(self.request, "You are now signed in.")
        return super().form_valid(form)


class EmailLogoutView(LogoutView):
    next_page = settings.LOGOUT_REDIRECT_URL
