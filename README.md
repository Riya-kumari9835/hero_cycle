# Hero Cycles - Dynamic Pricing Engine

This repository contains the solution for the Hero Cycles Tech Hiring Assignment. The application provides an interactive pricing engine built using **Django (Python)** and **Vanilla JavaScript + Tailwind CSS**.

## Part 1 — Problem Breakdown

### The Challenge
Hero Cycles sells thousands of configurations where the cost of individual parts (frames, gears, tyres) fluctuates over time. The sales team currently relies on Excel, which causes inefficiencies and errors because historical quotes may not match current pricing, and component costs change (e.g., a tyre priced at ₹200 in January changing to ₹230 by December).

### The Goal
Build a centralized, web-based Pricing Engine that:
1. Allows salespeople to input a configuration (Frame, Gear, Tyre).
2. Allows salespeople to select a specific date (historical or current) to calculate the price.
3. Instantly provides an accurate total price and a component-level breakdown based on the specific costs active on that selected date.

---

## Submission Checklist Responses

### Questions Thought of While Solving the Problem
1. **Are historical quotes immutable?** If a salesperson generated a quote in January for ₹1150, does changing the price of a tyre in December alter that old quote? *(Conclusion: Quotes must save a snapshot of the component prices at the exact time of creation to remain immutable).*
2. **What happens if a component has no price on a given date?** E.g., looking up a price for a component before it was manufactured or entered into the system. *(Conclusion: The system should throw a explicit, graceful `PriceNotFoundError` rather than silently failing or calculating $0).*
3. **How do we handle current/active prices?** *(Conclusion: Active prices have an `effective_to` date of `null`/`None`. They remain active indefinitely until superseded).*

### Assumptions Made
- **Taxation/Margins**: The prices stored in the database are assumed to be the final selling price of the component (inclusive of margin).
- **Currency**: The system is designed to use INR (₹) formatting to match the Indian market context of Hero Cycles.
- **Component Exclusivity**: A cycle configuration consists of exactly one Frame, one Gear set, and one Tyre set for simplicity in this MVP.

---

## Part 2 — Conceptual Solution & Pseudocode

### Conceptual Architecture
We used a **Service Layer Pattern** in Django to keep the views thin and modular. 
- **Models**: `Component`, `ComponentPriceLog` (stores historical prices with `effective_from` and `effective_to` dates), and `Quote`.
- **Service**: `PricingService.calculate_cycle_price(component_ids, target_date)` encapsulates all business logic, preventing database lookups from leaking into the View layer.
- **View**: A simple POST API that receives JSON, calls the Service, and returns JSON.

### Pseudocode (Pricing Logic)
```text
function calculate_cycle_price(component_ids, target_date):
    if target_date is not provided:
        target_date = TODAY()
    
    total_price = 0
    breakdown = []
    
    for each id in component_ids:
        component = get_component_by_id(id)
        
        // Find the active price for the specific target date
        price_log = ComponentPriceLog.where(
            component == component AND
            effective_from <= target_date AND
            (effective_to >= target_date OR effective_to is NULL)
        ).first()
        
        if price_log is NULL:
            throw PriceNotFoundError("No active price for component on this date")
            
        total_price += price_log.price
        breakdown.append({ component_details, price: price_log.price })
        
    return {
        target_date: target_date,
        total_price: total_price,
        breakdown: breakdown
    }
```

---

## Part 3 — Design Sensibility & UI
The frontend is a single-page interactive dashboard built with:
- **Tailwind CSS**: For a clean, responsive, and corporate look without writing custom CSS.
- **Vanilla JavaScript**: Fetch API is used to communicate with the Django backend asynchronously. Selecting a date or changing a component triggers an instant live update of the Total Price and Breakdown Table without reloading the page.

### Wireframes
Wireframes for the dashboard layout can be found in the `wireframes/` directory of this repository.

---

## Prompts Used (AI Assistance Disclosure)
As permitted by the assignment, AI assistance was utilized. Below are the core prompts used:

**Phase 1 Prompt**:
> Act as a Lead Backend Engineer. I am building a production-grade pricing engine in Django for Hero Cycles. The core requirement is handling fluctuating component costs over time (e.g., a tyre's price changes from January to December). Please generate the Python code for a Django app named pricing_engine with the following architecture: Models: ComponentCategory, Component, ComponentPriceLog, Quote. Provide a Django custom management command to seed dummy data for testing. Provide clean, modular Python code only.

**Phase 2 Prompt**:
> Act as a Python Architecture Expert. Our Django models are complete. Now, build the core Pricing Engine logic using a Service Layer pattern to keep the views thin. Create a class PricingService with a method calculate_cycle_price(component_ids: list, target_date=None). Handle Edge Cases: If a component lacks a defined price for the requested date, raise a custom PriceNotFoundError. Write a clean Django View that accepts a POST request...

**Phase 3 Prompt**:
> Act as a Senior Frontend Engineer. I need an interactive, highly professional dashboard interface for sales representatives to calculate custom bicycle configurations. Please generate a responsive HTML page using Tailwind CSS: Selection Panel, Live Dashboard, Visual Representation. Provide the complete templates/pricing/dashboard.html code and the corresponding client-side JavaScript. Ensure it looks corporate, clean, and bug-free.

**Phase 4 Prompt**:
> Act as a QA Automation Engineer. Generate comprehensive unit tests for the Django pricing_engine app to prove its reliability. Write tests in apps/pricing_engine/tests/test_services.py to systematically verify: Accurate total calculations using historical price logs, Graceful error handling, and Data immutability checks when saving the Quote snapshot. Use standard Django TestCase.

---

## How to Run Locally

1. **Install Dependencies**: `pip install django`
2. **Apply Migrations**: `python manage.py migrate`
3. **Seed Database**: `python manage.py seed_pricing_data`
   - *This will insert the ₹200 Jan / ₹230 Dec Tyre variance.*
4. **Run Server**: `python manage.py runserver`
5. **Access UI**: Open `http://127.0.0.1:8000/` in your browser.
