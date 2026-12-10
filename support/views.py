from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from . import emails
from .forms import ContactForm
from .models import SupportTicket


@login_required
def contact(request):
    form = ContactForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        ticket = form.save(commit=False)
        ticket.user = request.user
        ticket.name = request.user.display_name
        ticket.email = request.user.email
        ticket.save()
        emails.notify_new_ticket(ticket)
        messages.success(request, f"تیکت شما با شماره‌ی {ticket.ticket_no} ثبت شد.")
        return redirect("support:ticket", ticket_no=ticket.ticket_no)
    return render(request, "support/contact.html", {"form": form})


@login_required
def my_tickets(request):
    tickets = SupportTicket.objects.filter(user=request.user)
    return render(request, "support/my_tickets.html", {"tickets": tickets})


@login_required
def ticket_detail(request, ticket_no):
    # فقط صاحب تیکت می‌تواند آن را ببیند؛ برای دیگران مثل «پیدا نشد» است
    ticket = get_object_or_404(SupportTicket, ticket_no=ticket_no, user=request.user)
    return render(request, "support/ticket.html", {"ticket": ticket})
