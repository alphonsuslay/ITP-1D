=============================================================================
ERIC'S WONDERLAND - TICKET BOOKING WEB APP
=============================================================================

A theme park ticket booking web app made with Python and Streamlit.
Visitors pick a date, choose their tickets, enter their contact details and
receive a booking reference.


REQUIREMENTS
------------
- Python (tested with 3.14.0)
- streamlit (tested with 1.66.1)
- streamlit-shadcn-ui (tested with 1.5.0)
- An internet connection to load the Figtree font


HOW TO RUN
----------
1. Open a terminal in the project folder.

2. Install the packages (only needed once):

       python -m pip install streamlit streamlit-shadcn-ui

3. Start the app:

       python -m streamlit run app.py

4. The app opens in your web browser. If it does not, open the address shown
   in the terminal (usually http://localhost:8501).

5. To stop the app, press Ctrl+C in the terminal.

Run the command from the project folder, so that the app can find the banner
picture and the theme file.


HOW TO USE
----------
1. Date      Pick a visit date on the calendar, then click "Book Now".
2. Tickets   Pick a ticket type and the number of tickets, then click
             "Check Out".
3. Checkout  Enter your name, email and phone number, then click
             "Check Out" to receive your booking reference.


BOOKING RULES
-------------
- Dates from today up to 180 days ahead can be booked.
  (Tomorrow is selected when the app opens.)
- Up to 10 tickets for each age group.
- At least 1 ticket is needed to check out.
- Name must not be blank.
- Email must contain "@" and ".".
- Phone number must have at least 8 digits. Spaces and "+" are allowed.


TICKET PRICES
-------------
Price of one ticket = base price x day multiplier x ticket type multiplier

Base price:
    Child (ages 4 to 12)             SGD 35
    Adult (ages 13 to 59)            SGD 50
    Elderly (ages 60 and above)      SGD 40

Day multiplier:
    Monday to Thursday               x 1.0
    Friday to Sunday                 x 1.5

Ticket type multiplier:
    Standard                         x 1.0
    Multi-Day Pass                   x 0.8
    Special Experience               x 1.1

Example: 2 adult Standard tickets on a Friday
    50 x 1.5 x 1.0 x 2 = SGD 150.00


PROJECT FILES
-------------
app.py                    Frontend: the pages the visitor sees and clicks
mylibrary.py              Backend: pricing rules and price calculation
.streamlit/config.toml    Theme: colours, font and corner style
eric wonderland.webp      Banner picture on the Date page
README.txt                This file

(Python creates the __pycache__ folder automatically. It can be deleted.)


TESTING THE PRICES
------------------
To check the price calculation without opening the web app, run:

    python mylibrary.py

Expected output:

    Day of week: 5
    Day type: weekend
    Total: SGD 150.0


CHANGING THE APP
----------------
- Prices and multipliers:   "Pricing Settings" at the top of mylibrary.py
- Park name, ticket text,
  ticket limit, booking
  window and banner:        "1. Settings" in app.py
- Colours and font:         .streamlit/config.toml

The age group keys and ticket type names must be the same in app.py and
mylibrary.py. If you change one, change the other too.

The price labels ("Fri to Sun" / "Mon to Thu") are typed as text in app.py.
If you change the weekend days in mylibrary.py, update these labels too.
The booking limits and prices listed in this README also need to be updated
by hand.


LIMITATIONS
-----------
- No real payment is taken.
- Bookings are not saved. They are lost when the browser session ends.
- No confirmation email is sent, although the confirmation screen shows a
  message saying that one has been.
- The booking reference is random and is not checked for duplicates.
- The Multi-Day Pass does not ask for the number of days. Each ticket is
  charged once, using the price for the starting date.
