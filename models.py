# [OOP] Class Definition: A blueprint for creating objects.
# Here, 'User' is a base class that defines common attributes for all user types.
class User:
    def __init__(self, id, name, email, role, address, phone):
        self.id = id
        self.name = name
        self.email = email
        self.role = role
        self.address = address
        self.phone = phone

# [OOP] Inheritance: 'Customer' inherits from 'User'.
# It automatically gets all attributes (id, name, etc.) from the parent 'User' class.
class Customer(User):
    def __init__(self, id, name, email, address, phone):
        # [OOP] Polymorphism/Super: calling the parent class's constructor.
        super().__init__(id, name, email, "customer", address, phone)

# [OOP] Inheritance: 'Driver' also inherits from 'User', showing reusability.
class Driver(User):
    def __init__(self, id, name, email, address, phone):
        super().__init__(id, name, email, "driver", address, phone)

class Admin(User):
    def __init__(self, id, name, email, address, phone):
        super().__init__(id, name, email, "admin", address, phone)

# [OOP] Class: Another independent class representing a Booking entity.
class Booking:
    def __init__(self, id, customer_id, driver_id, pickup, dropoff, date, time, status):
        self.id = id
        self.customer_id = customer_id
        self.driver_id = driver_id
        self.pickup = pickup
        self.dropoff = dropoff
        self.date = date
        self.time = time
        self.status = status
