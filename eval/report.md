# Evaluation report

Date: 2026-10-23 · Mode: demo (offline embeddings, extractive answers) · top_k=5 · min_relevance=0.2

## Summary

| Metric | Value |
|---|---|
| questions | 22 |
| retrieval hit rate | 89% |
| citation accuracy | 89% |
| answer correctness | 89% |
| refusal accuracy | 100% |
| false refusal rate | 6% |
| mean top score answerable | 0.352 |
| mean top score unanswerable | 0.0 |

## Per question

| # | Question | Expected | Retrieved? | Cited? | Correct? | Top score |
|---|---|---|---|---|---|---|
| 1 | How many days do customers have to return a product bought on our website? | SOP_Returns_and_Refunds.pdf p.1 | ✅ | ✅ | ✅ | 0.39 |
| 2 | How long does it take for a refund to reach the customer? | SOP_Returns_and_Refunds.pdf p.2 | ❌ | ❌ | ❌ | 0.24 |
| 3 | Can an agent extend the return window without asking a team lead? | SOP_Returns_and_Refunds.pdf p.2 | ✅ | ✅ | ✅ | 0.32 |
| 4 | What does a blinking amber status light mean? | Lumen_Thermostat_Product_Guide.pdf p.3 | ✅ | ✅ | ✅ | 0.22 |
| 5 | Does the thermostat work on 5 GHz Wi-Fi? | Lumen_Thermostat_Product_Guide.pdf p.2 | ✅ | ✅ | ✅ | 0.30 |
| 6 | How much does the C-Wire Adapter cost for the T2? | Lumen_Thermostat_Product_Guide.pdf p.2 | ✅ | ✅ | ✅ | 0.40 |
| 7 | Is Lumen compatible with electric baseboard heaters? | Lumen_Thermostat_Product_Guide.pdf p.1 | ✅ | ✅ | ✅ | 0.34 |
| 8 | How do I factory reset the thermostat? | Lumen_Thermostat_Product_Guide.pdf p.3 | ✅ | ✅ | ✅ | 0.43 |
| 9 | How long is the warranty on the T2 Pro? | Warranty_Policy.pdf p.1 | ✅ | ✅ | ✅ | 0.41 |
| 10 | What happens if the customer doesn't send back the defective unit after getting a replacement? | Warranty_Policy.pdf p.2 | ❌ | ❌ | ❌ | 0.00 |
| 11 | Does the warranty cover installation labor? | Warranty_Policy.pdf p.2 | ✅ | ✅ | ✅ | 0.47 |
| 12 | How much is the Lumen Plus subscription? | Support_FAQ.pdf p.2 | ✅ | ✅ | ✅ | 0.28 |
| 13 | How many members can be invited to one home? | Support_FAQ.pdf p.1 | ✅ | ✅ | ✅ | 0.39 |
| 14 | What are the support hours on Saturday? | Support_FAQ.pdf p.2 | ✅ | ✅ | ✅ | 0.27 |
| 15 | What should an agent do if a customer reports a burning smell? | SOP_Escalation_and_Ticket_Handling.pdf p.2 | ✅ | ✅ | ✅ | 0.28 |
| 16 | What is the first response target for a P2 ticket? | SOP_Escalation_and_Ticket_Handling.pdf p.1 | ✅ | ✅ | ✅ | 0.36 |
| 17 | How many room sensors can be paired with one thermostat? | Room_Sensor_Quick_Start.pdf p.1 | ✅ | ✅ | ✅ | 0.59 |
| 18 | What battery does the room sensor use? | Room_Sensor_Quick_Start.pdf p.1 | ✅ | ✅ | ✅ | 0.65 |
| 19 | Do we offer professional installation and how much does it cost? | *refuse* | — | — | ✅ | 0.00 |
| 20 | What is the company's parental leave policy? | *refuse* | — | — | ✅ | 0.00 |
| 21 | Can customers pay for a thermostat in monthly installments? | *refuse* | — | — | ✅ | 0.00 |
| 22 | What is the best recipe for sourdough bread? | *refuse* | — | — | ✅ | 0.00 |

## Answers

**1. How many days do customers have to return a product bought on our website?**

> Customers may return any Lumen product purchased directly from brightlinehome.com within 45 days of the delivery date for a full refund. [1] Products purchased from third-party retailers must be returned to that retailer under its own policy. [1]
> 
> Sources:
> [1] SOP Returns and Refunds, p. 1

**2. How long does it take for a refund to reach the customer?**

> Products with physical damage caused by the customer are not eligible for a refund but may be eligible for a repair quote. [1] Customers may return any Lumen product purchased directly from brightlinehome.com within 45 days of the delivery date for a full refund. [1]
> 
> Sources:
> [1] SOP Returns and Refunds, p. 1

**3. Can an agent extend the return window without asking a team lead?**

> Requests outside the 45-day window require approval from a Support Team Lead. [2] Agents may approve a one-time goodwill exception of up to 15 additional days without escalation if the customer has had no previous exception. [1]
> 
> Sources:
> [1] SOP Returns and Refunds, p. 2

**4. What does a blinking amber status light mean?**

> Blinking amber: no Wi-Fi connection. [1] Blinking blue: in pairing mode. [1]
> 
> Sources:
> [1] Lumen Thermostat Product Guide, p. 3

**5. Does the thermostat work on 5 GHz Wi-Fi?**

> Lumen connects to 2.4 GHz Wi-Fi networks only; 5 GHz-only networks are not supported. [2] Blinking amber: no Wi-Fi connection. [1]
> 
> Sources:
> [1] Lumen Thermostat Product Guide, p. 3
> [2] Lumen Thermostat Product Guide, p. 2

**6. How much does the C-Wire Adapter cost for the T2?**

> If the home has no C-wire, the customer must install the C-Wire Adapter, which is included with the T2 Pro and sold separately for the T2 at $24.99. [1] Each Lumen T2 package contains the thermostat display, a wall base plate, four mounting screws, wire labels, a trim plate, and the C-Wire Adapter (included with T2 Pro only). [2]
> 
> Sources:
> [1] Lumen Thermostat Product Guide, p. 2
> [2] Lumen Thermostat Product Guide, p. 1

**7. Is Lumen compatible with electric baseboard heaters?**

> Lumen is NOT compatible with 120V/240V line-voltage systems such as electric baseboard heaters. [1] This guide covers the Lumen T2 and Lumen T2 Pro models. [1]
> 
> Sources:
> [1] Lumen Thermostat Product Guide, p. 1

**8. How do I factory reset the thermostat?**

> To factory reset a Lumen thermostat, press and hold the display ring for 15 seconds until the screen shows 'Reset?', then confirm. [1] A factory reset removes all schedules, Wi-Fi credentials and the device's link to the customer account. [1]
> 
> Sources:
> [1] Lumen Thermostat Product Guide, p. 3

**9. How long is the warranty on the T2 Pro?**

> Lumen T2 Pro thermostats carry a 3-year limited warranty. [1] This guide covers the Lumen T2 and Lumen T2 Pro models. [2]
> 
> Sources:
> [1] Warranty Policy, p. 1
> [2] Lumen Thermostat Product Guide, p. 1

**10. What happens if the customer doesn't send back the defective unit after getting a replacement?**

> I couldn't find this in our documents, so I don't want to guess. Please check with a team lead or rephrase the question.

**11. Does the warranty cover installation labor?**

> Installation labor costs are not covered. [1] The warranty does not cover damage from improper installation, water damage, power surges, use with incompatible line-voltage systems, or cosmetic wear. [1]
> 
> Sources:
> [1] Warranty Policy, p. 2

**12. How much is the Lumen Plus subscription?**

> Lumen Plus is an optional subscription at $3.99 per month or $39 per year. [1] This guide covers the Lumen T2 and Lumen T2 Pro models. [2]
> 
> Sources:
> [1] Support FAQ, p. 2
> [2] Lumen Thermostat Product Guide, p. 1

**13. How many members can be invited to one home?**

> Invited members get full control except removing the home or deleting the account. [1] Up to 8 members can be added per home. [1]
> 
> Sources:
> [1] Support FAQ, p. 1

**14. What are the support hours on Saturday?**

> A: Phone and chat support are available Monday to Friday, 8 AM to 8 PM Eastern Time, and Saturday 9 AM to 5 PM Eastern Time. [1]
> 
> Sources:
> [1] Support FAQ, p. 2

**15. What should an agent do if a customer reports a burning smell?**

> Escalate to Tier 2 when a solid red status light persists after the wiring has been checked, when a firmware update fails twice, or when the customer reports a burning smell. [1] For any burning smell, instruct the customer to switch off power at the breaker immediately and mark the ticket P1. [1]
> 
> Sources:
> [1] SOP Escalation and Ticket Handling, p. 2

**16. What is the first response target for a P2 ticket?**

> First response targets are 1 hour for P1, 4 business hours for P2, and 1 business day for P3. [1] P2 (high): device offline or not controlling the HVAC system, without a safety risk. [1]
> 
> Sources:
> [1] SOP Escalation and Ticket Handling, p. 1

**17. How many room sensors can be paired with one thermostat?**

> Up to 6 Room Sensors can be paired with one thermostat. [1] Keep the sensor within 15 meters of the thermostat during pairing. [1]
> 
> Sources:
> [1] Room Sensor Quick Start, p. 1

**18. What battery does the room sensor use?**

> Pull the battery tab, then in the app choose Add Device > Room Sensor. [1] The Room Sensor uses one CR2477 coin battery, which typically lasts up to 2 years. [1]
> 
> Sources:
> [1] Room Sensor Quick Start, p. 1

**19. Do we offer professional installation and how much does it cost?**

> I couldn't find this in our documents, so I don't want to guess. Please check with a team lead or rephrase the question.

**20. What is the company's parental leave policy?**

> I couldn't find this in our documents, so I don't want to guess. Please check with a team lead or rephrase the question.

**21. Can customers pay for a thermostat in monthly installments?**

> I couldn't find this in our documents, so I don't want to guess. Please check with a team lead or rephrase the question.

**22. What is the best recipe for sourdough bread?**

> I couldn't find this in our documents, so I don't want to guess. Please check with a team lead or rephrase the question.
