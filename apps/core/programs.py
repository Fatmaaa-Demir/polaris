"""Resolve the active academic program for the current request."""

from apps.accounts.models import ProgramMembership
from apps.catalog.models import Program

SESSION_KEY = "active_program_id"


def programs_for(user, role=None):
    if not getattr(user, "is_authenticated", False):
        return Program.objects.none()
    if user.is_superuser:
        return Program.objects.order_by("code")
    qs = ProgramMembership.objects.filter(user=user)
    if role:
        qs = qs.filter(role=role)
    return Program.objects.filter(pk__in=qs.values("program_id")).order_by("code")


def active_program(request):
    if not request.user.is_authenticated:
        return None
    allowed = getattr(request, "_available_programs", None)
    if allowed is None:
        allowed = list(programs_for(request.user))
        request._available_programs = allowed
    chosen = request.session.get(SESSION_KEY)
    if chosen:
        try:
            chosen_id = int(chosen)
        except (TypeError, ValueError):
            chosen_id = None
        if chosen_id is not None:
            for program in allowed:
                if program.pk == chosen_id:
                    return program
    return allowed[0] if allowed else None
