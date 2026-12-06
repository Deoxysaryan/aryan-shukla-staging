"""Students and freshers: the offers shown on the audience page."""
from audience_offer_film import render

SCENES = (
    (("Marketing",),
     ("Pick an audience, write for them", "and choose where to reach them.")),
    (("Sales",),
     ("Ask what buyers need, explain", "your offer and follow up.")),
    (("Project management",),
     ("Break work into tasks, set deadlines", "and flag what's blocked.")),
    (("Soft skills",),
     ("Work with teammates, take feedback", "and handle disagreements.")),
    (("Communication",),
     ("Write a clear update, present an idea", "and ask for what you need.")),
)

if __name__ == "__main__":
    render("first-brief", "Students and freshers", SCENES)
