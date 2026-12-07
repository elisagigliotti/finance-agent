# Spending Categories of the Assistant

## How transactions are categorized
Card transactions carry a Merchant Category Code (MCC), a 4-digit code that classifies the business. The assistant maps each MCC to one of 12 categories with a fixed table; descriptions are used only when the MCC is missing, and a language model only as a last resort.

## Category list
- groceries: supermarkets (MCC 5411), food stores (5499), wholesale clubs (5300), discount stores (5310), liquor stores (5921).
- dining: restaurants (5812), bars (5813), fast food (5814).
- transport: service stations (5541), tolls (4784), commuter transport (4111), taxis (4121), car repair (7538).
- bills_utilities: electricity, gas and water (4900), telecommunications (4814), cable TV (4899).
- home: furniture, hardware, gardening, cleaning services.
- shopping: department stores (5311), clothing, electronics, books, digital goods.
- health_personal_care: pharmacies (5912), doctors (8011), dentists (8021), hospitals (8062), barbers (7230).
- entertainment: cinema, sports clubs, amusement parks, betting (7995).
- travel: airlines (4511), hotels (7011), cruise lines, travel agencies.
- financial_services: insurance (6300), tax preparation, legal and accounting services.
- money_transfer: money transfers (MCC 4829).
- other: every code not listed above.

## Money transfers
Transfers (MCC 4829) are not consumption: they often hide rent, family support or moving money between accounts. For this reason they count as needs in the 50/30/20 rule.
