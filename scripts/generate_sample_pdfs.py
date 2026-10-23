"""Generate a small set of FICTIONAL company PDFs for demo and testing.

"Brightline Home" and the "Lumen" product line are invented. Replace the files
in data/pdfs/ with real documents and re-run ingestion; nothing else changes.

Usage:  python scripts/generate_sample_pdfs.py
"""
from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

OUT = Path(__file__).resolve().parents[1] / "data" / "pdfs"

# Each document: filename -> list of pages; each page is a list of (style, text).
DOCS = {
    "Lumen_Thermostat_Product_Guide.pdf": [
        [("h1", "Lumen Smart Thermostat - Product Guide"),
         ("p", "Version 3.2. Published by Brightline Home, Inc. This guide covers the Lumen T2 and Lumen T2 Pro models."),
         ("h2", "1. What's in the box"),
         ("p", "Each Lumen T2 package contains the thermostat display, a wall base plate, four mounting screws, wire labels, "
               "a trim plate, and the C-Wire Adapter (included with T2 Pro only). The T2 Pro also includes one Room Sensor."),
         ("h2", "2. Compatibility"),
         ("p", "Lumen works with 24V heating and cooling systems, including gas furnaces, heat pumps with auxiliary heat, "
               "and boilers. Lumen is NOT compatible with 120V/240V line-voltage systems such as electric baseboard heaters. "
               "Customers can check compatibility at any time using the in-app Compatibility Checker.")],
        [("h2", "3. Installation"),
         ("p", "Typical installation takes 25 to 40 minutes. Always switch off power at the breaker before removing the old thermostat. "
               "Label each wire using the included wire labels before disconnecting it."),
         ("p", "A C-wire (common wire) is required for continuous power on the Lumen T2. If the home has no C-wire, "
               "the customer must install the C-Wire Adapter, which is included with the T2 Pro and sold separately for the T2 at $24.99."),
         ("h2", "4. Wi-Fi setup"),
         ("p", "Lumen connects to 2.4 GHz Wi-Fi networks only; 5 GHz-only networks are not supported. "
               "Enterprise networks that require a web login page (captive portals) are also not supported.")],
        [("h2", "5. Status light codes"),
         ("p", "Solid green: connected and working normally. Blinking blue: in pairing mode. "
               "Blinking amber: no Wi-Fi connection. Solid red: wiring fault detected - the system is shut down for safety. "
               "Blinking red: firmware update failed; hold the display button for 10 seconds to retry."),
         ("h2", "6. Factory reset"),
         ("p", "To factory reset a Lumen thermostat, press and hold the display ring for 15 seconds until the screen shows 'Reset?', "
               "then confirm. A factory reset removes all schedules, Wi-Fi credentials and the device's link to the customer account."),
         ("h2", "7. Specifications"),
         ("p", "Display: 3.5-inch color touchscreen. Operating temperature range: 0 to 40 degrees C. Temperature accuracy: plus or minus 0.5 degrees C. "
               "Supported stages: up to 2 heat / 2 cool on the T2, and up to 3 heat / 2 cool on the T2 Pro.")],
    ],
    "SOP_Returns_and_Refunds.pdf": [
        [("h1", "Standard Operating Procedure: Returns and Refunds"),
         ("p", "Document ID SOP-CS-004. Owner: Customer Support Operations. Effective date: March 1, 2026."),
         ("h2", "1. Return window"),
         ("p", "Customers may return any Lumen product purchased directly from brightlinehome.com within 45 days of the delivery date "
               "for a full refund. Products purchased from third-party retailers must be returned to that retailer under its own policy."),
         ("h2", "2. Eligibility"),
         ("p", "Returned items must include all original accessories. Opened products are accepted. "
               "Products with physical damage caused by the customer are not eligible for a refund but may be eligible for a repair quote.")],
        [("h2", "3. Process for support agents"),
         ("p", "Step 1: Verify the order number in the Order Console. Step 2: Confirm the delivery date is within 45 days. "
               "Step 3: Create a Return Merchandise Authorization (RMA) in the Order Console. Step 4: Email the prepaid return label "
               "using the 'Return Label' macro. Step 5: Tag the ticket 'return-initiated'."),
         ("h2", "4. Refund timing"),
         ("p", "Refunds are issued to the original payment method within 5 business days after the warehouse receives and inspects the item. "
               "Agents must not promise a faster timeline."),
         ("h2", "5. Exceptions and escalation"),
         ("p", "Requests outside the 45-day window require approval from a Support Team Lead. "
               "Agents may approve a one-time goodwill exception of up to 15 additional days without escalation if the customer "
               "has had no previous exception.")],
    ],
    "Warranty_Policy.pdf": [
        [("h1", "Brightline Home Limited Warranty"),
         ("p", "Applies to all Lumen thermostats and Room Sensors sold in the United States and Canada."),
         ("h2", "Warranty period"),
         ("p", "Lumen T2 thermostats carry a 2-year limited warranty. Lumen T2 Pro thermostats carry a 3-year limited warranty. "
               "Room Sensors carry a 1-year limited warranty. The warranty period begins on the original purchase date."),
         ("h2", "What is covered"),
         ("p", "The warranty covers defects in materials and workmanship under normal use. "
               "Brightline Home will repair or replace the defective product at its discretion.")],
        [("h2", "What is not covered"),
         ("p", "The warranty does not cover damage from improper installation, water damage, power surges, "
               "use with incompatible line-voltage systems, or cosmetic wear. Installation labor costs are not covered."),
         ("h2", "Making a claim"),
         ("p", "To make a warranty claim, the customer needs the device serial number (shown under Settings > About) and proof of purchase. "
               "Support agents create a warranty case in the Order Console and ship an advance replacement once the case is approved. "
               "The customer must return the defective unit within 30 days of receiving the replacement, "
               "or the replacement will be charged at full retail price.")],
    ],
    "Support_FAQ.pdf": [
        [("h1", "Customer Support FAQ"),
         ("p", "Internal reference for the support team. Last reviewed: August 2026."),
         ("h2", "Q: Does Lumen work without Wi-Fi?"),
         ("p", "A: Yes. Lumen keeps running its last saved schedule and can be adjusted on the device itself. "
               "Remote control from the app, energy reports and firmware updates require Wi-Fi."),
         ("h2", "Q: Can one account control multiple homes?"),
         ("p", "A: Yes. A single Brightline account supports up to 10 homes and up to 20 thermostats in total."),
         ("h2", "Q: How do I share access with family members?"),
         ("p", "A: In the app, go to Home Settings > Members > Invite. Invited members get full control except removing the home "
               "or deleting the account. Up to 8 members can be added per home.")],
        [("h2", "Q: Is there a subscription?"),
         ("p", "A: Core features are free. Lumen Plus is an optional subscription at $3.99 per month or $39 per year. "
               "It adds 24 months of energy history, monthly HVAC health reports, and filter-change reminders based on runtime."),
         ("h2", "Q: Does Lumen work with voice assistants?"),
         ("p", "A: Lumen works with Amazon Alexa, Google Home and Apple Home (via Matter). Setup instructions are in the app under Integrations."),
         ("h2", "Q: What are support hours?"),
         ("p", "A: Phone and chat support are available Monday to Friday, 8 AM to 8 PM Eastern Time, and Saturday 9 AM to 5 PM Eastern Time. "
               "Email tickets are answered within 1 business day.")],
    ],
    "SOP_Escalation_and_Ticket_Handling.pdf": [
        [("h1", "Standard Operating Procedure: Escalation and Ticket Handling"),
         ("p", "Document ID SOP-CS-011. Owner: Customer Support Operations."),
         ("h2", "1. Priority levels"),
         ("p", "P1 (urgent): no heating or cooling and an indoor temperature below 10 degrees C or above 32 degrees C, or any safety concern. "
               "P2 (high): device offline or not controlling the HVAC system, without a safety risk. "
               "P3 (normal): app questions, scheduling, account and billing questions."),
         ("h2", "2. Response targets"),
         ("p", "First response targets are 1 hour for P1, 4 business hours for P2, and 1 business day for P3.")],
        [("h2", "3. When to escalate to Tier 2"),
         ("p", "Escalate to Tier 2 when a solid red status light persists after the wiring has been checked, "
               "when a firmware update fails twice, or when the customer reports a burning smell. "
               "For any burning smell, instruct the customer to switch off power at the breaker immediately and mark the ticket P1."),
         ("h2", "4. Ticket notes"),
         ("p", "Every escalated ticket must include: device serial number, firmware version, HVAC system type, "
               "status light color, and the troubleshooting steps already completed.")],
    ],
    "Room_Sensor_Quick_Start.pdf": [
        [("h1", "Lumen Room Sensor - Quick Start"),
         ("p", "The Room Sensor measures temperature and occupancy so Lumen can balance comfort across rooms."),
         ("h2", "Setup"),
         ("p", "Pull the battery tab, then in the app choose Add Device > Room Sensor. Keep the sensor within 15 meters of the thermostat during pairing. "
               "Up to 6 Room Sensors can be paired with one thermostat."),
         ("h2", "Battery"),
         ("p", "The Room Sensor uses one CR2477 coin battery, which typically lasts up to 2 years. The app shows a low-battery warning at 15% remaining."),
         ("h2", "Placement"),
         ("p", "Mount the sensor about 1.5 meters above the floor, away from direct sunlight, vents, and exterior doors.")],
    ],
}


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    style_map = {"h1": styles["Title"], "h2": styles["Heading2"], "p": styles["BodyText"]}
    for name, pages in DOCS.items():
        story = []
        for i, page in enumerate(pages):
            for kind, text in page:
                story.append(Paragraph(text, style_map[kind]))
                story.append(Spacer(1, 6))
            if i < len(pages) - 1:
                story.append(PageBreak())
        SimpleDocTemplate(str(OUT / name), pagesize=LETTER, title=name[:-4].replace("_", " ")).build(story)
        print(f"wrote {name} ({len(pages)} pages)")


if __name__ == "__main__":
    build()
