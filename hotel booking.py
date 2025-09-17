import sys
from datetime import datetime, timedelta
import re


# Initial Data
guests = {"Alyssa": 20, "Luigi": 32}
apartments = {
    "U12swan": {"rate": 95.0, "capacity": 2},
    "U209duck": {"rate": 106.7, "capacity": 3},
    "U49goose": {"rate": 145.2, "capacity": 4}
}
supplementary_items = {
    "car_park": 25,
    "breakfast": 21,
    "toothpaste": 5,
    "extra_bed": 50
}
booking_history = {}

# Helper functions
def input_alpha(guest): #checks if input provided is only letters
    while True:
        name = input(guest).strip()
        if name.isalpha():
            return name
        print("Names should only contain letters (no numbers or spaces). Please try again.")

def input_date(date): #checks if date is in australian date format
    while True:
        date_str = input(date).strip()
        try:
            return datetime.strptime(date_str, "%d/%m/%Y")
        except ValueError:
            print("Invalid date. Please use the format d/m/yyyy (e.g. 25/08/2025).")

def input_apartment(): #checks if apartment id exists
    while True:
        apt_id = input("Enter apartment ID (e.g. U12swan): ").strip()
        if apt_id in apartments:
            print(f"You selected {apt_id} → ${apartments[apt_id]['rate']:.2f} per night")
            return apt_id
        print("That apartment doesn't exist. Available options are:", ", ".join(apartments.keys()))

def input_yes_no(prompt): #yes = y and no = n
    while True:
        ans = input(prompt).lower().strip()
        if ans in ("y", "n"):
            return ans
        print("Please answer with 'y' for yes or 'n' for no.")

def input_item(): #checks if item exists 
    while True:
        item_id = input("Enter supplementary item ID: ").strip()
        if item_id in supplementary_items:
            print(f"Added {item_id} → ${supplementary_items[item_id]:.2f}")
            return item_id
        print("That's not on the list. Available items:", ", ".join(supplementary_items.keys()))

def input_quantity(max_qty=None): # checks if quantity is valid
    while True:
        try:
            q = int(input("Enter quantity: ").strip())
            if q <= 0:
                print("Quantity must be at least 1")
            elif max_qty is not None and q > max_qty:
                print(f"Quantity cannot exceed {max_qty}")
            else:
                return q
        except ValueError:
            print("Please enter a valid number.")

# Apartment booking
def make_booking():
    try:
        print("\nWelcome to Debuggers Hut - let's create your booking.\n")
        guest_name = input_alpha("Guest name: ")

        while True:
            try:
                num_guests = int(input("Number of guests: "))
                if num_guests <= 0:
                    print("Number of guests must be positive.")
                else:
                    break
            except ValueError:
                print("Please enter a valid number.")

        apt_id = input_apartment()

        # Input booking, check-in and check-out dates with validation
        while True:
            booking_date = input_date("Booking date (d/m/yyyy): ")
            check_in = input_date("Check-in date (d/m/yyyy): ")
            check_out = input_date("Check-out date (d/m/yyyy): ")

            if check_in <= booking_date:
                print("Booking date should be before the check-in date. Please try again.")
                continue
            if check_out <= check_in:
                print("Check-out date must be AFTER the check-in date. Please try again.")
                continue
            break

        # Calculate stay length
        length_stay = (check_out - check_in).days
        if length_stay < 1 or length_stay > 7:
            print("Stay length must be between 1 and 7 nights. Booking cancelled.")
            return

        rate = apartments[apt_id]["rate"]
        capacity = apartments[apt_id]["capacity"]

        if num_guests > capacity:
            print(f"Capacity exceeded! {apt_id} fits {capacity} guests.")
            if input_yes_no("Would you like to add extra beds? (y/n): ") == "y":
                qty = input_quantity(max_qty=2)
                capacity += qty
                print(f"Capacity increased to {capacity} with {qty} extra bed(s).")
            if num_guests > capacity:
                print("Booking cancelled - still exceeds maximum capacity.")
                return

        total_cost = rate * length_stay
        reward_points = round(total_cost)

        orders = []
        while input_yes_no("Do you want to order a supplementary item(breakfast, car park, etc.)? (y/n): ") == "y":
            item_id = input_item()
            price = supplementary_items[item_id]
            qty = input_quantity()
            cost = price * qty
            if input_yes_no(f"Confirm {qty} x {item_id} for ${cost:.2f}? (y/n): ") == "y":
                orders.append((item_id, qty, price, cost))
                total_cost += cost
                print(f"Item added. Running total: ${total_cost:.2f}")
            else:
                print("Item cancelled.")

        if guest_name in guests and guests[guest_name] >= 100:
            print(f"{guest_name}, you currently have {guests[guest_name]} reward points.")
            if input_yes_no("Would you like to redeem them for a discount? (y/n): ") == "y":
                redeemable = (guests[guest_name] // 100) * 10
                total_cost -= redeemable
                guests[guest_name] -= (redeemable // 10) * 100
                print(f"Discount applied: -${redeemable:.2f}. New total: ${total_cost:.2f}")

        guests[guest_name] = guests.get(guest_name, 0) + reward_points #accumlated reward points

        booking_history.setdefault(guest_name, []).append({
            "apartment": apt_id,
            "orders": orders,
            "cost": total_cost,
            "rewards": reward_points
        })
        #final booking receipt
        print("\n" + "=" * 55)
        print("      Debuggers Hut Serviced Apartments - Receipt")
        print("=" * 55)
        print(f"Guest:           {guest_name}")
        print(f"Guests:          {num_guests}")
        print(f"Apartment:       {apt_id} → ${rate:.2f} per night")
        print(f"Check-in:        {check_in.strftime('%d/%m/%Y')}")
        print(f"Check-out:       {check_out.strftime('%d/%m/%Y')}")
        print(f"Stay length:     {length_stay} night(s)")
        print(f"Booking date:    {booking_date.strftime('%d/%m/%Y')}")
        print("-" * 55)

        if orders:
            print("Extras ordered:")
            for (item_id, qty, price, cost) in orders:
                print(f" - {qty} x {item_id} @ ${price:.2f} → ${cost:.2f}")
            print("-" * 55)

        print(f"Final cost:      ${total_cost:.2f} (AUD)")
        print(f"Rewards earned:  {reward_points} pts")
        print("\nThank you for booking with Debuggers Hut. Enjoy your stay!")
        print("=" * 55)

    except Exception as e:
        print("An unexpected error occurred during booking:", str(e))

# Main Menu
def menu():
    while True:
        print("\n====== Debuggers Hut Menu ======") 
        print("1. Make a booking")
        print("2. Add or update an apartment")
        print("3. Add or update supplementary items")
        print("4. View guests & rewards")
        print("5. View apartments")
        print("6. View supplementary items")
        print("7. View booking history")
        print("8. Exit")
        choice = input("Choose an option (1-8): ").strip()
        if choice == "1": #make a booking
            make_booking()

        elif choice == "2": #add or update apartment
            try:
                data = input("Enter apartment info (id rate capacity): ").split()
                if len(data) != 3:
                    print("Invalid format. Example: U10swan 120.5 3")
                    continue
                apt_id, rate, cap = data[0], data[1], data[2]
                pattern = r"^U\d+[swan/goose/duck]+$" #ensures valid apartment id formats
                if not re.match(pattern, apt_id):
                    print("Invalid apartment ID format! Example: U12swan, U49goose, U209duck")
                    continue
                rate = float(rate)
                cap = int(cap)
                apartments[apt_id] = {"rate": rate, "capacity": cap}
                print("Apartment added or updated successfully.")
                for apt_id, details in apartments.items():
                    print(apt_id, details["rate"], details["capacity"])
            except ValueError:
                print("Rate must be a number and capacity must be an integer.")
            except Exception as e:
                print("Error adding apartment:", str(e))

        elif choice == "3": #add or update supplementary items
            while True:
                data = input("Enter items in the format: id price, id price, ...: ")
                try:
                    pairs = [p.strip().split() for p in data.split(",")]
                    for p in pairs:
                        if len(p) != 2:
                            raise ValueError
                        supplementary_items[p[0]] = float(p[1])
                    print("Items added or updated successfully.")
                    for item_id, price in supplementary_items.items():
                        print(f"Item: {item_id}, Price: ${price:.2f}")
                    break
                except Exception:
                    print("Invalid format. Please try again.")

        elif choice == "4": #view guests and rewards
            print("\nGuests & Rewards:")
            for g, r in guests.items():
                print(f" - {g}: {r} pts")

        elif choice == "5": #display apartment
            print("\nApartments:")
            for a, v in apartments.items():
                print(f" - {a}: ${v['rate']:.2f}/night (Capacity {v['capacity']})")

        elif choice == "6": #display supplementary items
            print("\nSupplementary Items:")
            for i, p in supplementary_items.items():
                print(f" - {i}: ${p:.2f}")

        elif choice == "7": #display booking and order history
            name = input_alpha("Enter guest name: ")
            if name in booking_history:
                print(f"\nThis is the booking and order history for {name}.")
                print(f"{'List':<8}{'Total Cost':<12}{'Earned Rewards'}")
                for idx, order in enumerate(booking_history[name], 1):
                    items = [f"{order['apartment']}"]
                    for item_id, qty, _, _ in order['orders']:
                        items.append(f"{qty} x {item_id}")
                    items_str = ", ".join(items)
                    print(f"Order {idx} {items_str} {order['cost']:.1f} {order['rewards']}")
            else:
                print("No booking history found for this guest.")

        elif choice == "8": #exit menu
            print("Exiting program... Goodbye!")
            sys.exit()

        else: #invalid input
            print("Invalid option. Please choose a number from 1 to 8.")

# Main Function
if __name__ == "__main__":
    menu()
