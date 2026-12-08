"""Single source of truth for the survey.

Copy each question into Google Forms EXACTLY as written (title + options), so the
CSV export lines up with analyze_survey.py. Run this file to print a copy-paste
version:  python survey/questions.py > survey/google_form_questions.md

Rules: no commas inside option text (Google exports checkbox answers comma-separated).
"""

ABANDON_REASONS = [
    "Delivery/handling/small-cart fees added at checkout",
    "Minimum order value not met",
    "An item I needed was out of stock",
    "Price was higher than another app or local shop",
    "Delivery time was longer than I expected",
    "I was only browsing or comparing prices",
    "Coupon or offer did not apply",
    "Could not find the item I wanted",
    "Payment failed or was slow",
    "Took too long to build the cart",
    "Other",
]

QUESTIONS = [
    {"id": "Q1", "type": "single", "title": "Q1. What is your age group?",
     "options": ["Under 18", "18-24", "25-34", "35-44", "45-54", "55+"]},
    {"id": "Q2", "type": "single", "title": "Q2. Who do you mostly shop for?",
     "options": ["Just me (hostel/PG/alone)", "Me and flatmates", "My family", "Someone else"]},
    {"id": "Q3", "type": "checkbox", "title": "Q3. Which quick-commerce apps have you used in the last 30 days?",
     "options": ["Blinkit", "Zepto", "Swiggy Instamart", "BigBasket BB Now", "Flipkart Minutes", "Amazon Now", "JioMart", "None", "Other"]},
    {"id": "Q4", "type": "single", "title": "Q4. How often do you order from quick-commerce apps?",
     "options": ["Almost daily", "2-3 times a week", "About once a week", "2-3 times a month", "Once a month or less"]},
    {"id": "Q5", "type": "single", "title": "Q5. In the last 30 days did you add items to a cart and leave without ordering?",
     "options": ["Yes - several times", "Yes - once or twice", "No", "Not sure"]},
    {"id": "Q6", "type": "checkbox", "title": "Q6. If yes: why did you leave without ordering? (select all that apply)",
     "options": ABANDON_REASONS},
    {"id": "Q7", "type": "single", "title": "Q7. If yes: what was the BIGGEST reason?",
     "options": ABANDON_REASONS},
    {"id": "Q8", "type": "single", "title": "Q8. In the last 3 months have you switched your main quick-commerce app?",
     "options": ["Yes", "No", "I use several apps equally"]},
    {"id": "Q9", "type": "checkbox", "title": "Q9. Why do you switch or use another app? (select all that apply)",
     "options": ["Lower prices or better discounts", "Faster delivery", "Item available there", "Lower fees",
                 "Easier app to use", "Better offers on payment apps or cards", "Friends or family use it", "Other"]},
    {"id": "Q10", "type": "single", "title": "Q10. In a typical order how many items have you bought before?",
     "options": ["Almost all", "More than half", "About half", "Less than half", "Almost none"]},
    {"id": "Q11", "type": "single", "title": "Q11. How long does it usually take you to build a cart?",
     "options": ["Under 2 minutes", "2-5 minutes", "5-10 minutes", "More than 10 minutes"]},
    {"id": "Q12", "type": "scale", "title": "Q12. How likely would you use a one-tap 'Reorder my usual' cart that you can edit before paying? (1 = not at all 5 = definitely)",
     "options": ["1", "2", "3", "4", "5"]},
    {"id": "Q13", "type": "text", "title": "Q13. Describe the last time you left a cart or switched apps. What happened?",
     "options": []},
]

if __name__ == "__main__":
    print("# Google Form: Quick-commerce ordering habits (2 minutes)\n")
    print("Form description to paste:\n")
    print("> I'm a student researching how people use quick-commerce apps (Blinkit, Zepto, Instamart...). "
          "Takes 2 minutes. Anonymous - no name, phone or email collected.\n")
    print("Settings: turn OFF 'Collect email addresses'. Make Q1-Q5, Q8, Q10-Q12 required; "
          "Q6, Q7, Q9, Q13 optional.\n")
    kind = {"single": "Multiple choice", "checkbox": "Checkboxes", "scale": "Linear scale 1-5", "text": "Paragraph"}
    for q in QUESTIONS:
        print(f"## {q['title']}\n*Type: {kind[q['type']]}*\n")
        for o in q["options"] if q["type"] != "scale" else []:
            print(f"- {o}")
        print()
