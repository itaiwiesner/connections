"""Custom admin for puzzles."""

from __future__ import annotations

import json

from django import forms
from django.contrib import admin, messages
from django.contrib.admin import ModelAdmin
from django.http import HttpRequest, HttpResponse, HttpResponseRedirect
from django.shortcuts import render
from django.urls import path, reverse
from django.utils.html import format_html

from .clock import today_in_jerusalem
from .domain import GameStatus
from .importer import UploadValidationError, save_upload
from .models import Puzzle
from .validation import validate_publish_date


class PuzzleFilter(admin.SimpleListFilter):
    title = "Status"
    parameter_name = "puzzle_status"

    def lookups(self, request, model_admin) -> list[tuple[str, str]]:
        return (
            ("draft", "Drafts"),
            ("upcoming", "Upcoming"),
            ("past", "Past"),
        )

    def queryset(self, request, queryset):
        value = request.GET.get(self.parameter_name)
        if value == "draft":
            return queryset.filter(is_published=False)
        if value == "upcoming":
            return queryset.filter(date__gt=today_in_jerusalem())
        if value == "past":
            return queryset.filter(date__lte=today_in_jerusalem())
        return queryset


def _is_editable_date(puzzle: Puzzle) -> bool:
    # Only drafts and future puzzles may be edited or deleted.
    if puzzle.date is None:
        return True
    return puzzle.date > today_in_jerusalem()


class PuzzleAdminForm(forms.ModelForm):
    class Meta:
        model = Puzzle
        fields = ["date", "is_published", "difficulty"]

    def clean(self):
        cleaned = super().clean()
        puzzle: Puzzle = self.instance
        puzzle.date = cleaned.get("date")
        puzzle.is_published = cleaned.get("is_published", False)
        puzzle.difficulty = cleaned.get("difficulty", "")
        if puzzle.is_published:
            if puzzle.date is None:
                self.add_error("date", "Required for a published puzzle.")
            else:
                validate_publish_date(
                    puzzle.date,
                    today=today_in_jerusalem(),
                    exclude_puzzle_id=puzzle.pk,
                )
            if not puzzle.difficulty:
                self.add_error("difficulty", "Choose a difficulty.")
        return cleaned


class PuzzleAdmin(ModelAdmin):
    form = PuzzleAdminForm
    list_display = ("date", "is_published", "difficulty", "win_rate", "preview")
    list_filter = (PuzzleFilter, "difficulty")

    def has_change_permission(self, request, obj=None) -> bool:
        return obj is None or _is_editable_date(obj)

    def has_delete_permission(self, request, obj=None) -> bool:
        return obj is None or _is_editable_date(obj)

    def win_rate(self, obj: Puzzle | None) -> str | float:
        if obj is None:
            return "-"
        games = obj.games.filter(status__in=[GameStatus.WON, GameStatus.LOST])
        if not games.exists():
            return "-"
        return round(
            games.filter(status=GameStatus.WON).count() / games.count(),
            2,
        )

    def preview(self, obj: Puzzle | None) -> str:
        if obj is None:
            return "-"
        url = reverse("admin:game_puzzle_preview", args=[obj.pk])
        return format_html('<a href="{}">Preview</a>', url)

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        from datetime import timedelta

        today = today_in_jerusalem()
        missing = []
        for offset in range(1, 8):
            day = today + timedelta(days=offset)
            if not Puzzle.objects.filter(date=day).exists():
                missing.append(day.isoformat())
        extra_context["missing_upcoming_dates"] = missing
        return super().changelist_view(request, extra_context)

    def get_urls(self):
        custom = [
            path(
                "upload/",
                self.admin_site.admin_view(self.upload_view),
                name="game_puzzle_upload",
            ),
            path(
                "<int:pk>/preview/",
                self.admin_site.admin_view(self.preview_view),
                name="game_puzzle_preview",
            ),
        ]
        # Custom patterns come first so they are not swallowed by the
        # "<path:object_id>/" catch-all redirect in the default URLs.
        return custom + super().get_urls()

    def preview_view(self, request: HttpRequest, pk: int) -> HttpResponse:
        puzzle = self.get_queryset(request).get(pk=pk)
        groups = list(puzzle.groups.prefetch_related("cards").all())
        return render(
            request,
            "game/puzzle_preview.html",
            {"puzzle": puzzle, "groups": groups},
        )

    def upload_view(self, request: HttpRequest) -> HttpResponse:
        if request.method == "POST":
            form = PuzzleUploadForm(request.POST, request.FILES)
            if form.is_valid():
                raw = form.cleaned_data["file"].read()
                try:
                    data = json.loads(raw)
                except json.JSONDecodeError:
                    self.message_user(
                        request,
                        "The file must contain a JSON array.",
                        level=messages.ERROR,
                    )
                else:
                    try:
                        save_upload(data)
                    except UploadValidationError as error:
                        for index, fields in error.errors.items():
                            for field, field_errors in fields.items():
                                for message in field_errors:
                                    self.message_user(
                                        request,
                                        f"Puzzle {index} field {field}: {message}",
                                        level=messages.ERROR,
                                    )
                    else:
                        self.message_user(
                            request, f"Loaded {len(data)} puzzle(s).", messages.INFO
                        )
                return HttpResponseRedirect(reverse("admin:game_puzzle_changelist"))
        else:
            form = PuzzleUploadForm()
        return render(request, "game/puzzle_upload_form.html", {"form": form})


class PuzzleUploadForm(forms.Form):
    file = forms.FileField()


admin.site.register(Puzzle, PuzzleAdmin)
