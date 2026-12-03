# Ayubo Fitness

Ayubo Fitness is a small desktop app for trying out gym membership and training-package options. It walks you through a simple sign-up screen, lets you choose a membership and optional extras, then puts the costs together in an invoice-style summary.

The project is built with Python and Tkinter, with a dark theme and fitness images loaded from the web.

## What you can do

- Create an account for the current app session.
- Choose a daily, weekly, or monthly membership for a student, adult, or senior.
- Add a personal trainer and select an optional Yoga, Zumba, or CrossFit package.
- Include extra training hours and, when the membership lasts more than one day, an overnight bootcamp fee.
- Review the calculated total in a printable-style summary screen.

The “My Memberships” and “Gym Schedule & Info” pages are placeholders for now. Account details and calculations are held in memory, so they are not saved when you close the app.

## Requirements

- Python 3 with Tkinter available
- Tkinter (included with most standard Python installations)
- `requests`
- Pillow

## Run it

Open a terminal in the project folder and install the two external dependencies:

```bash
python -m pip install requests Pillow
```

Then start the app:

```bash
python "Gaffur (programming).py"
```

The app downloads its page images when they are first needed, so an internet connection is needed for the artwork. If an image cannot be loaded, the app displays a plain fallback instead.

## Pricing

All amounts are in AED. Membership prices are charged per selected unit:

| Membership | Student | Adult | Senior |
| --- | ---: | ---: | ---: |
| Daily | 8 | 12 | 6 |
| Weekly | 50 | 70 | 40 |
| Monthly | 160 | 220 | 130 |

A personal trainer costs AED 10 per membership day. Training packages are priced by the number of weeks in the membership; extra hours are charged per week above each package's included hours.

| Package | Base price per week | Included hours per week | Extra per hour |
| --- | ---: | ---: | ---: |
| Yoga | AED 60 | 4 | AED 8 |
| Zumba | AED 70 | 5 | AED 10 |
| CrossFit | AED 90 | 6 | AED 15 |

An overnight bootcamp adds AED 70 once if the membership is longer than one day (AED 30 trainer fee plus AED 40 facility fee).

## A note on the project

This is a learning project and a lightweight pricing demo, not a production membership or payment system. It does not process payments or persist account information.
