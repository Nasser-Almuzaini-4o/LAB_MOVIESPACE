from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render

from .forms import ActorForm
from .models import Actor


def actor_list(request):
    query = request.GET.get("q", "").strip()
    actors = Actor.objects.annotate(movie_count=Count("movies", distinct=True))
    if query:
        actors = actors.filter(name__icontains=query)
    return render(request, "actors/actor_list.html", {"actors": actors, "query": query})


def actor_detail(request, pk):
    actor = get_object_or_404(
        Actor.objects.prefetch_related("movies__movie_categories"),
        pk=pk,
    )
    return render(request, "actors/actor_detail.html", {"actor": actor})


def actor_create(request):
    form = ActorForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
    )
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        return redirect("actor_detail", pk=actor.pk)
    return render(
        request,
        "actors/actor_form.html",
        {"form": form, "page_title": "Add an actor", "submit_label": "Create actor"},
    )


def actor_update(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    form = ActorForm(
        request.POST if request.method == "POST" else None,
        request.FILES if request.method == "POST" else None,
        instance=actor,
    )
    if request.method == "POST" and form.is_valid():
        actor = form.save()
        return redirect("actor_detail", pk=actor.pk)
    return render(
        request,
        "actors/actor_form.html",
        {
            "form": form,
            "actor": actor,
            "page_title": "Edit actor",
            "submit_label": "Save changes",
        },
    )


def actor_delete(request, pk):
    actor = get_object_or_404(Actor, pk=pk)
    if request.method == "POST":
        actor.delete()
        return redirect("actor_list")
    return render(
        request,
        "actors/confirm_delete.html",
        {
            "item": actor,
            "item_type": "actor",
            "cancel_url": "actor_detail",
            "cancel_pk": actor.pk,
        },
    )
