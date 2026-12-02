# =============================================================================
# Eric's Wonderland - Ticket Booking Web App (Frontend)
# =============================================================================
# This file controls what the visitor sees and clicks.
# Prices are calculated in mylibrary.py (the backend).
# See README.txt for how to install and run the app.
#
# Sections:
#   1. Settings
#   2. Remembering values
#   3. Helper functions
#   4. Date page
#   5. Tickets page
#   6. Checkout page
#   7. Main program
#
# How Streamlit works:
#   Every click or input change runs this WHOLE file again, from top to bottom.
#   Normal variables are reset each time, so anything we need to remember is
#   stored in st.session_state.
# =============================================================================

import calendar   # lists the dates in each week of a month
import datetime   # works with dates
import random     # makes the random booking reference number

import streamlit as st
import streamlit_shadcn_ui as ui   # styled alert and card components

import mylibrary   # our backend: pricing rules


# =============================================================================
# 1. SETTINGS
# Change names, descriptions or limits here and the whole app updates.
# Prices are in mylibrary.py.
# =============================================================================

PARK_NAME = "Eric's Wonderland"
BANNER_IMAGE = "eric wonderland.webp"   # banner picture on the Date page

# Steps shown in the timeline, in order
TIMELINE_STEPS = ["Date", "Tickets", "Checkout"]

MAX_TICKETS_PER_GROUP = 10   # ticket limit for each age group
BOOKING_WINDOW_DAYS = 180    # how many days ahead visitors can book

TODAY = datetime.date.today()
TOMORROW = TODAY + datetime.timedelta(days=1)
LAST_BOOKABLE_DATE = TODAY + datetime.timedelta(days=BOOKING_WINDOW_DAYS)

# Ticket types shown on the Tickets page.
# The names (e.g. "Standard") are also sent to the backend, so they must
# match TICKET_TYPE_MULTIPLIERS in mylibrary.py.
TICKET_TYPES = {
    "Standard": {
        "icon": "🎟️",
        "title": PARK_NAME + " One-Day Ticket",
        "description": "Full-day admission to every zone, ride and show in the park.",
    },
    "Multi-Day Pass": {
        "icon": "🗓️",
        "title": PARK_NAME + " Multi-Day Pass",
        "description": "Visit on consecutive days starting from your chosen date.",
    },
    "Special Experience": {
        "icon": "⭐",
        "title": PARK_NAME + " Special Experience",
        "description": "Admission plus express queue, a guided tour and a character meet-and-greet.",
    },
}

# Age groups. The key (e.g. "child") must match BASE_PRICES in mylibrary.py.
# The value is the label shown to the visitor.
AGE_GROUPS = {
    "child": "Child (Ages 4 to 12)",
    "adult": "Adult (Ages 13 to 59)",
    "elderly": "Elderly (Ages 60 and above)",
}


# =============================================================================
# 2. REMEMBERING VALUES (st.session_state)
# =============================================================================
# The app remembers these values between clicks:
#
#   play_date        date the visitor picked
#   calendar_month   month shown on the calendar (stored as the 1st of the month)
#   ticket_type      selected ticket type
#   qty_child        number of child tickets
#   qty_adult        number of adult tickets
#   qty_elderly      number of elderly tickets
#   name             contact name
#   email            contact email
#   phone            contact phone number
#   errors           problems found with the contact details
#   booking_ref      booking reference (None means not booked yet)
#
# st.navigation remembers the current page, so we do not store it.
# =============================================================================

def get_starting_values():
    """Return the values used when the app opens or a new booking starts."""
    starting_values = {
        "play_date": TOMORROW,
        "calendar_month": TOMORROW.replace(day=1),
        "ticket_type": "Standard",
        "name": "",
        "email": "",
        "phone": "",
        "errors": [],
        "booking_ref": None,
    }

    # One ticket counter for each age group
    for group in AGE_GROUPS:
        starting_values["qty_" + group] = 0

    return starting_values


def set_starting_values():
    """Create any value that does not exist yet (happens on the first run)."""
    starting_values = get_starting_values()
    for name in starting_values:
        if name not in st.session_state:
            st.session_state[name] = starting_values[name]


def keep_box_values():
    """Stop input values from being lost when the visitor changes page.

    Streamlit deletes an input's value when the input is not on the screen.
    For example, ticket numbers would be lost on the Checkout page.
    Saving each value again on every run prevents this.
    """
    box_names = ["ticket_type", "name", "email", "phone"]
    for group in AGE_GROUPS:
        box_names.append("qty_" + group)

    for name in box_names:
        st.session_state[name] = st.session_state[name]


def start_new_booking():
    """Reset everything to the starting values."""
    starting_values = get_starting_values()
    for name in starting_values:
        st.session_state[name] = starting_values[name]


# =============================================================================
# 3. HELPER FUNCTIONS
# Small jobs used by the pages below.
# =============================================================================

# ----- Moving between pages --------------------------------------------------

def go_to_page(page):
    """Open DATE_PAGE, TICKETS_PAGE or CHECKOUT_PAGE (see Main program)."""
    st.switch_page(page)


# ----- The order (sent to the backend) ---------------------------------------

def build_order():
    """Put the visitor's choices into one dictionary for the backend.

    Example:
        {"date": datetime.date(2026, 11, 20),
         "ticket_type": "Standard",
         "tickets": {"child": 1, "adult": 2, "elderly": 0}}
    """
    tickets = {}
    for group in AGE_GROUPS:
        tickets[group] = st.session_state["qty_" + group]

    order = {
        "date": st.session_state.play_date,
        "ticket_type": st.session_state.ticket_type,
        "tickets": tickets,
    }
    return order


def count_tickets(order):
    """Return the total number of tickets in the order."""
    total_tickets = 0
    for group in order["tickets"]:
        total_tickets = total_tickets + order["tickets"][group]
    return total_tickets


# ----- Turning values into text ----------------------------------------------

def format_price(amount):
    """150 -> "SGD 150.00" """
    return f"SGD {amount:.2f}"   # .2f shows 2 decimal places


def format_date(date):
    """datetime.date(2026, 11, 20) -> "Fri, 20 Nov 2026" """
    return date.strftime("%a, %d %b %Y")


def get_price_label(date):
    """Say whether the date uses weekday or weekend prices."""
    if mylibrary.get_day_type(date) == "weekend":
        return "Weekend price (Fri to Sun)"
    else:
        return "Weekday price (Mon to Thu)"


def get_ticket_label(name):
    """Return the button text, e.g. "🎟️ Standard"."""
    return TICKET_TYPES[name]["icon"] + " " + name


# ----- Calendar months -------------------------------------------------------

def get_previous_month(first_day_of_month):
    """1 Jan 2027 -> 1 Dec 2026"""
    if first_day_of_month.month == 1:
        return datetime.date(first_day_of_month.year - 1, 12, 1)
    else:
        return datetime.date(first_day_of_month.year, first_day_of_month.month - 1, 1)


def get_next_month(first_day_of_month):
    """1 Dec 2026 -> 1 Jan 2027"""
    if first_day_of_month.month == 12:
        return datetime.date(first_day_of_month.year + 1, 1, 1)
    else:
        return datetime.date(first_day_of_month.year, first_day_of_month.month + 1, 1)


# ----- Checking the contact details ------------------------------------------

def check_details(name, email, phone):
    """Return a list of problems. An empty list means all details are valid."""
    errors = []

    # Name: must not be blank
    if name.strip() == "":
        errors.append("Please enter your name.")

    # Email: must contain "@" and "."
    if "@" not in email or "." not in email:
        errors.append("Please enter a valid email address.")

    # Phone: ignoring spaces and "+", must be at least 8 digits and digits only
    phone_digits = phone.replace(" ", "").replace("+", "")
    if not phone_digits.isdigit() or len(phone_digits) < 8:
        errors.append("Please enter a valid phone number (at least 8 digits).")

    return errors


def make_booking_reference():
    """Return a random booking reference, e.g. "EW482913"."""
    return "EW" + str(random.randint(100000, 999999))


# ----- Showing things on the screen ------------------------------------------

def get_button_type(is_selected):
    """Selected buttons are filled in; other buttons show an outline."""
    if is_selected:
        return "primary"
    else:
        return "secondary"


def show_timeline(current_step):
    """Show the timeline and progress bar at the top of a page.
    current_step: 0 = Date, 1 = Tickets, 2 = Checkout,
                  3 = booking confirmed (all steps done)
    """
    columns = st.columns(len(TIMELINE_STEPS))

    for i in range(len(TIMELINE_STEPS)):
        step_name = TIMELINE_STEPS[i]
        with columns[i]:
            if i < current_step:
                # Finished step: green with a tick
                st.badge(step_name, icon=":material/check_circle:", color="green", width="stretch")
            elif i == current_step:
                # Current step: main theme colour
                st.badge(step_name, icon=":material/radio_button_checked:", color="primary", width="stretch")
            else:
                # Upcoming step: grey
                st.badge(step_name, icon=":material/radio_button_unchecked:", color="gray", width="stretch")

    # Progress bar: on step 1 of 3 it is one third full, and so on
    steps_reached = min(current_step + 1, len(TIMELINE_STEPS))
    st.progress(steps_reached / len(TIMELINE_STEPS))


def show_summary_bar(show_ticket_type):
    """Show a box summarising the visitor's choices.

    Returns True if "Modify" was clicked.
    """
    with st.container(border=True):
        col1, col2, col3, col4 = st.columns([1.2, 1, 1, 0.8], vertical_alignment="center")

        with col1:
            st.caption("Attraction")
            st.write(PARK_NAME)

        with col2:
            st.caption("Date")
            st.write(format_date(st.session_state.play_date))

        with col3:
            # Only the Checkout page shows the ticket type
            if show_ticket_type:
                st.caption("Ticket")
                st.write(st.session_state.ticket_type)

        with col4:
            modify_clicked = st.button("Modify", icon="✏️", type="tertiary", key="modify")

    return modify_clicked


# =============================================================================
# 4. DATE PAGE
# Banner and calendar.
# =============================================================================

def show_date_page():
    """Draw the whole Date page."""
    show_timeline(current_step=0)
    show_banner()
    show_calendar()
    show_date_page_footer()


def show_banner():
    """Show the banner picture, park name and welcome message."""
    with st.container(border=True):
        st.image(BANNER_IMAGE, width="stretch")
        st.title(PARK_NAME, text_alignment="center")
        # :orange[...] uses the gold colour from the theme
        st.markdown(":orange[**Thrilling rides and shows for the whole family.**] Welcome in and enjoy the ride!", text_alignment="center")


def show_calendar():
    """Show the calendar for picking a visit date."""
    st.header("Book Your Tickets Now", text_alignment="center")

    with st.container(border=True):
        show_month_switcher()
        show_weekday_names()
        show_days()
        st.caption(f":orange[**Fri to Sun**] use weekend prices. Tickets can be booked up to {BOOKING_WINDOW_DAYS} days in advance.")


def show_month_switcher():
    """Show the top row of the calendar:  ‹  November 2026  › """
    month = st.session_state.calendar_month
    col_prev, col_title, col_next = st.columns([1, 4, 1], vertical_alignment="center")

    with col_prev:
        # Cannot go back before the current month
        is_first_month = month <= TODAY.replace(day=1)
        if st.button("‹", disabled=is_first_month, width="stretch", key="prev_month"):
            st.session_state.calendar_month = get_previous_month(month)
            st.rerun()

    with col_title:
        st.subheader(month.strftime("%B %Y"), text_alignment="center")

    with col_next:
        # Cannot go past the last bookable month
        is_last_month = month >= LAST_BOOKABLE_DATE.replace(day=1)
        if st.button("›", disabled=is_last_month, width="stretch", key="next_month"):
            st.session_state.calendar_month = get_next_month(month)
            st.rerun()


def show_weekday_names():
    """Show the row of day names, with weekend days in gold."""
    weekday_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    columns = st.columns(7)

    for i in range(7):
        day_number = i + 1   # 1 = Monday ... 7 = Sunday

        # The backend decides which days count as the weekend
        if day_number in mylibrary.WEEKEND_DAYS:
            label = ":orange[**" + weekday_names[i] + "**]"
        else:
            label = "**" + weekday_names[i] + "**"

        with columns[i]:
            st.caption(label, text_alignment="center")


def show_days():
    """Show one button for each day, in rows of 7 (Monday to Sunday)."""
    month = st.session_state.calendar_month

    # A list of weeks, each containing 7 dates. The first and last weeks
    # may include dates from the previous or next month.
    weeks = calendar.Calendar().monthdatescalendar(month.year, month.month)

    # Outer loop: each week (row). Inner loop: each day (column).
    for week in weeks:
        columns = st.columns(7)

        for i in range(7):
            day = week[i]

            # Leave a blank space for dates outside this month
            if day.month != month.month:
                continue

            can_book = TODAY <= day <= LAST_BOOKABLE_DATE
            is_selected = day == st.session_state.play_date

            with columns[i]:
                clicked = st.button(
                    str(day.day),
                    type=get_button_type(is_selected),
                    disabled=not can_book,
                    width="stretch",
                    key="day_" + str(day),
                )
                if clicked:
                    st.session_state.play_date = day
                    st.rerun()


def show_date_page_footer():
    """Show the selected date, its price type and the "Book Now" button."""
    st.divider()

    with st.container(border=True):
        st.caption("Your date")
        st.subheader(format_date(st.session_state.play_date))
        st.caption(get_price_label(st.session_state.play_date))

        if st.button("Book Now", type="primary", width="stretch", key="next"):
            go_to_page(TICKETS_PAGE)


# =============================================================================
# 5. TICKETS PAGE
# Ticket type and number of tickets.
# =============================================================================

def show_tickets_page():
    """Draw the whole Tickets page."""
    show_timeline(current_step=1)
    show_ticket_type_buttons()

    with st.container(border=True):
        show_ticket_details()
        st.divider()
        show_ticket_quantity_boxes()

    st.divider()

    # "Modify" goes back to the calendar
    if show_summary_bar(show_ticket_type=False):
        go_to_page(DATE_PAGE)

    show_tickets_checkout_box()


def show_ticket_type_buttons():
    """Show the ticket type buttons (only one can be selected)."""
    st.segmented_control(
        "Ticket type",
        options=list(TICKET_TYPES.keys()),
        format_func=get_ticket_label,
        required=True,        # one option is always selected
        width="stretch",
        key="ticket_type",    # saves the choice to st.session_state.ticket_type
    )


def show_ticket_details():
    """Show information about the selected ticket type."""
    ticket = TICKET_TYPES[st.session_state.ticket_type]

    st.subheader(ticket["icon"] + " " + ticket["title"])
    st.badge(st.session_state.ticket_type, color="orange")
    st.write(ticket["description"])

    st.write("Dated Admission Ticket Age Group")
    for group in AGE_GROUPS:
        st.markdown("- " + AGE_GROUPS[group])


def show_ticket_quantity_boxes():
    """Show one number box for each age group, side by side."""
    group_keys = list(AGE_GROUPS.keys())
    columns = st.columns(len(group_keys))

    for i in range(len(group_keys)):
        group = group_keys[i]
        with columns[i]:
            st.number_input(
                AGE_GROUPS[group],
                min_value=0,
                max_value=MAX_TICKETS_PER_GROUP,
                step=1,
                key="qty_" + group,   # saves the number to st.session_state
            )


def show_tickets_checkout_box():
    """Show the price breakdown, total and "Check Out" button."""
    order = build_order()
    total_price = mylibrary.calculate_total(order)   # price from the backend
    total_tickets = count_tickets(order)

    with st.container(border=True):
        if total_tickets == 0:
            st.caption("Pick at least one ticket to see the price.")
        else:
            # One row per chosen age group: quantity on the left, cost on the right
            for group in AGE_GROUPS:
                quantity = order["tickets"][group]
                if quantity > 0:
                    one_ticket = mylibrary.get_ticket_price(group, order["date"], order["ticket_type"])
                    col_item, col_cost = st.columns([3, 1])
                    with col_item:
                        st.write(f"{AGE_GROUPS[group]} × {quantity}")
                    with col_cost:
                        st.markdown(format_price(one_ticket * quantity), text_alignment="right")
            st.divider()

        st.caption("Total")
        st.subheader(format_price(total_price))
        st.caption(f"{total_tickets} tickets · {get_price_label(order['date'])}")

        # Disabled until at least one ticket is chosen
        if st.button("Check Out", type="primary", disabled=total_tickets == 0, width="stretch", key="next"):
            go_to_page(CHECKOUT_PAGE)


# =============================================================================
# 6. CHECKOUT PAGE
# Contact details, checkout and booking confirmation.
# =============================================================================

def show_checkout_page():
    """Draw the whole Checkout page."""
    # Mark every step as finished once the booking is confirmed
    if st.session_state.booking_ref is not None:
        show_timeline(current_step=3)
    else:
        show_timeline(current_step=2)

    # "Modify" goes back to the Tickets page
    if show_summary_bar(show_ticket_type=True):
        go_to_page(TICKETS_PAGE)

    # After checkout, show the confirmation instead of the form
    if st.session_state.booking_ref is not None:
        show_confirmation()
        return

    order = build_order()

    # The page can be opened directly (/checkout), so check tickets were chosen
    if count_tickets(order) == 0:
        ui.alert("No tickets yet", "Pick at least one ticket before checking out.", key="no_tickets_alert")
        if st.button("Choose tickets", type="primary", key="choose_tickets"):
            go_to_page(TICKETS_PAGE)
        return

    total_price = mylibrary.calculate_total(order)   # price from the backend

    col_order, col_details = st.columns([1, 1.2], gap="large")
    with col_order:
        show_order_summary(order, total_price)
    with col_details:
        back_clicked, checkout_clicked = show_details_form(total_price)

    if back_clicked:
        go_to_page(TICKETS_PAGE)

    if checkout_clicked:
        check_out()


def show_order_summary(order, total_price):
    """Show the tickets chosen and the total price."""
    with st.container(border=True):
        st.subheader("Your Order")

        # Only list age groups with at least one ticket
        for group in AGE_GROUPS:
            quantity = order["tickets"][group]
            if quantity > 0:
                st.write(f"{AGE_GROUPS[group]} × {quantity}")

        st.divider()
        ui.metric_card("Total", format_price(total_price), description=get_price_label(order["date"]), key="order_total_card")


def show_details_form(total_price):
    """Show the contact details form.

    Returns two True/False values: (back_clicked, checkout_clicked).

    A form sends all its values together when one of its buttons is pressed,
    so values filled in by browser autofill are picked up too.
    Buttons inside a form must use st.form_submit_button.
    """
    with st.form("details_form", enter_to_submit=False):
        st.subheader("Your Details")
        st.text_input("Full Name", key="name")
        st.text_input("Email", key="email")
        st.text_input("Phone Number", key="phone")

        # Show problems found the last time "Check Out" was pressed
        for error in st.session_state.errors:
            st.error(error)

        col1, col2 = st.columns(2, vertical_alignment="center")
        with col1:
            back_clicked = st.form_submit_button("Back", icon="⬅️", type="tertiary", key="back")
        with col2:
            checkout_clicked = st.form_submit_button(
                "Check Out · " + format_price(total_price), type="primary", width="stretch", key="next"
            )

    return back_clicked, checkout_clicked


def check_out():
    """Check the contact details and confirm the booking if they are valid."""
    errors = check_details(st.session_state.name, st.session_state.email, st.session_state.phone)
    st.session_state.errors = errors

    if len(errors) == 0:
        st.session_state.booking_ref = make_booking_reference()

    st.rerun()   # redraw the page to show errors or the confirmation


def show_confirmation():
    """Show the booking reference and a summary of the booking."""
    order = build_order()
    total_price = mylibrary.calculate_total(order)

    st.success(f"Thank you, {st.session_state.name}! Your booking reference is **{st.session_state.booking_ref}**.", title="Booking Confirmed 🎉")
    st.write(f"A confirmation has been sent to {st.session_state.email}.")   # display only, no email is sent

    # Two matching lists: row labels and their values
    items = ["Date", "Ticket Type"]
    details = [format_date(order["date"]), order["ticket_type"]]

    for group in AGE_GROUPS:
        items.append(AGE_GROUPS[group])
        details.append(str(order["tickets"][group]))

    items.append("Total Paid")
    details.append(format_price(total_price))

    # Show each label on the left and its value on the right
    with st.container(border=True):
        for i in range(len(items)):
            col_item, col_detail = st.columns(2)
            with col_item:
                st.write(items[i])
            with col_detail:
                st.write("**" + details[i] + "**")

    if st.button("New Booking", type="primary", key="next"):
        start_new_booking()
        go_to_page(DATE_PAGE)


# =============================================================================
# 7. MAIN PROGRAM
# Streamlit runs this part every time the page reloads.
# =============================================================================

st.set_page_config(page_title=PARK_NAME + " Tickets", page_icon="🎟️", layout="centered")

set_starting_values()
keep_box_values()

# Each st.Page connects a page function above to a page in the app
DATE_PAGE = st.Page(show_date_page, title="Date", icon="📅", url_path="date", default=True)
TICKETS_PAGE = st.Page(show_tickets_page, title="Tickets", icon="🎟️", url_path="tickets")
CHECKOUT_PAGE = st.Page(show_checkout_page, title="Checkout", icon="🧾", url_path="checkout")

# Hide Streamlit's menu (our timeline and buttons are used instead),
# then draw the current page
current_page = st.navigation([DATE_PAGE, TICKETS_PAGE, CHECKOUT_PAGE], position="hidden")
current_page.run()
