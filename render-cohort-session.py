"""Universities and incubators: the offers shown on the audience page."""
from audience_offer_film import render

SCENES = (
    (("Founder cohort workshops",),
     ("I help founders decide what to fix first", "in their own startups.")),
    (("One-to-one founder coaching",),
     ("I review a startup's marketing with its", "founder. We agree on what to do next.")),
    (("Student skills workshops",),
     ("I teach marketing and sales,", "project management, soft skills", "and communication.")),
    (("Guest sessions",),
     ("I give a one-off talk for founders", "or students on a topic we agree on.")),
)

if __name__ == "__main__":
    render("cohort-session", "Universities and incubators", SCENES)
