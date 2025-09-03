from sqlmodel import SQLModel, Field, Relationship, JSON, Column
from datetime import datetime
from typing import Optional, List, Dict, Any
from decimal import Decimal
from enum import Enum


# Enums for status tracking
class UserRole(str, Enum):
    CUSTOMER = "customer"
    RESTAURANT = "restaurant"
    DRIVER = "driver"


class OrderStatus(str, Enum):
    PENDING = "pending"
    ACCEPTED = "accepted"
    PREPARING = "preparing"
    READY_FOR_PICKUP = "ready_for_pickup"
    PICKED_UP = "picked_up"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


class PaymentStatus(str, Enum):
    PENDING = "pending"
    PAID = "paid"
    FAILED = "failed"
    REFUNDED = "refunded"


# Base User model for authentication
class User(SQLModel, table=True):
    __tablename__ = "users"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    email: str = Field(unique=True, max_length=255, regex=r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    password_hash: str = Field(max_length=255)
    role: UserRole
    is_active: bool = Field(default=True)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    customer_profile: Optional["Customer"] = Relationship(back_populates="user")
    restaurant_profile: Optional["Restaurant"] = Relationship(back_populates="user")
    driver_profile: Optional["Driver"] = Relationship(back_populates="user")


# Customer profile
class Customer(SQLModel, table=True):
    __tablename__ = "customers"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True)
    full_name: str = Field(max_length=200)
    phone_number: str = Field(max_length=20)
    default_address: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="customer_profile")
    orders: List["Order"] = Relationship(back_populates="customer")
    cart_items: List["CartItem"] = Relationship(back_populates="customer")


# Restaurant profile
class Restaurant(SQLModel, table=True):
    __tablename__ = "restaurants"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True)
    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    address: str = Field(max_length=500)
    phone_number: str = Field(max_length=20)
    cuisine_type: Optional[str] = Field(default=None, max_length=100)
    opening_hours: Optional[Dict[str, Any]] = Field(default={}, sa_column=Column(JSON))
    is_open: bool = Field(default=True)
    delivery_fee: Decimal = Field(default=Decimal("0"), decimal_places=2, max_digits=10)
    minimum_order: Decimal = Field(default=Decimal("0"), decimal_places=2, max_digits=10)
    rating: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=3)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="restaurant_profile")
    menu_items: List["MenuItem"] = Relationship(back_populates="restaurant")
    orders: List["Order"] = Relationship(back_populates="restaurant")
    promotions: List["Promotion"] = Relationship(back_populates="restaurant")


# Driver profile
class Driver(SQLModel, table=True):
    __tablename__ = "drivers"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id", unique=True)
    full_name: str = Field(max_length=200)
    phone_number: str = Field(max_length=20)
    vehicle_type: str = Field(max_length=50)
    license_plate: str = Field(max_length=20)
    is_available: bool = Field(default=True)
    current_location: Optional[str] = Field(default=None, max_length=200)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    user: User = Relationship(back_populates="driver_profile")
    deliveries: List["Order"] = Relationship(back_populates="driver")


# Menu categories
class MenuCategory(SQLModel, table=True):
    __tablename__ = "menu_categories"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=100)
    description: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    menu_items: List["MenuItem"] = Relationship(back_populates="category")


# Menu items
class MenuItem(SQLModel, table=True):
    __tablename__ = "menu_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    restaurant_id: int = Field(foreign_key="restaurants.id")
    category_id: Optional[int] = Field(foreign_key="menu_categories.id", default=None)
    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    price: Decimal = Field(decimal_places=2, max_digits=10)
    image_url: Optional[str] = Field(default=None, max_length=500)
    is_available: bool = Field(default=True)
    preparation_time: Optional[int] = Field(default=None)  # in minutes
    ingredients: Optional[List[str]] = Field(default=[], sa_column=Column(JSON))
    nutritional_info: Optional[Dict[str, Any]] = Field(default={}, sa_column=Column(JSON))
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    restaurant: Restaurant = Relationship(back_populates="menu_items")
    category: Optional[MenuCategory] = Relationship(back_populates="menu_items")
    cart_items: List["CartItem"] = Relationship(back_populates="menu_item")
    order_items: List["OrderItem"] = Relationship(back_populates="menu_item")


# Shopping cart items
class CartItem(SQLModel, table=True):
    __tablename__ = "cart_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key="customers.id")
    menu_item_id: int = Field(foreign_key="menu_items.id")
    quantity: int = Field(default=1, ge=1)
    special_instructions: Optional[str] = Field(default=None, max_length=500)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    customer: Customer = Relationship(back_populates="cart_items")
    menu_item: MenuItem = Relationship(back_populates="cart_items")


# Orders
class Order(SQLModel, table=True):
    __tablename__ = "orders"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    customer_id: int = Field(foreign_key="customers.id")
    restaurant_id: int = Field(foreign_key="restaurants.id")
    driver_id: Optional[int] = Field(foreign_key="drivers.id", default=None)
    order_number: str = Field(unique=True, max_length=50)
    status: OrderStatus = Field(default=OrderStatus.PENDING)
    payment_status: PaymentStatus = Field(default=PaymentStatus.PENDING)

    # Address and delivery info
    delivery_address: str = Field(max_length=500)
    delivery_phone: str = Field(max_length=20)
    delivery_notes: Optional[str] = Field(default=None, max_length=500)

    # Pricing
    subtotal: Decimal = Field(decimal_places=2, max_digits=10)
    delivery_fee: Decimal = Field(decimal_places=2, max_digits=10)
    tax_amount: Decimal = Field(default=Decimal("0"), decimal_places=2, max_digits=10)
    discount_amount: Decimal = Field(default=Decimal("0"), decimal_places=2, max_digits=10)
    total_amount: Decimal = Field(decimal_places=2, max_digits=10)

    # Timing
    estimated_delivery_time: Optional[datetime] = Field(default=None)
    pickup_time: Optional[datetime] = Field(default=None)
    delivered_time: Optional[datetime] = Field(default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    customer: Customer = Relationship(back_populates="orders")
    restaurant: Restaurant = Relationship(back_populates="orders")
    driver: Optional[Driver] = Relationship(back_populates="deliveries")
    order_items: List["OrderItem"] = Relationship(back_populates="order")
    status_history: List["OrderStatusHistory"] = Relationship(back_populates="order")


# Order items
class OrderItem(SQLModel, table=True):
    __tablename__ = "order_items"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id")
    menu_item_id: int = Field(foreign_key="menu_items.id")
    quantity: int = Field(ge=1)
    unit_price: Decimal = Field(decimal_places=2, max_digits=10)
    total_price: Decimal = Field(decimal_places=2, max_digits=10)
    special_instructions: Optional[str] = Field(default=None, max_length=500)

    # Snapshot of menu item at time of order
    item_name: str = Field(max_length=200)
    item_description: Optional[str] = Field(default=None, max_length=1000)

    # Relationships
    order: Order = Relationship(back_populates="order_items")
    menu_item: MenuItem = Relationship(back_populates="order_items")


# Order status history for tracking
class OrderStatusHistory(SQLModel, table=True):
    __tablename__ = "order_status_history"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    order_id: int = Field(foreign_key="orders.id")
    status: OrderStatus
    notes: Optional[str] = Field(default=None, max_length=500)
    created_by_user_id: Optional[int] = Field(foreign_key="users.id", default=None)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    order: Order = Relationship(back_populates="status_history")


# Promotions
class Promotion(SQLModel, table=True):
    __tablename__ = "promotions"  # type: ignore[assignment]

    id: Optional[int] = Field(default=None, primary_key=True)
    restaurant_id: int = Field(foreign_key="restaurants.id")
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    image_url: Optional[str] = Field(default=None, max_length=500)
    discount_type: str = Field(max_length=20)  # 'percentage' or 'fixed'
    discount_value: Decimal = Field(decimal_places=2, max_digits=10)
    minimum_order: Decimal = Field(default=Decimal("0"), decimal_places=2, max_digits=10)
    promo_code: Optional[str] = Field(default=None, max_length=50)
    start_date: datetime
    end_date: datetime
    is_active: bool = Field(default=True)
    max_uses: Optional[int] = Field(default=None)
    current_uses: int = Field(default=0)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    # Relationships
    restaurant: Restaurant = Relationship(back_populates="promotions")


# Non-persistent schemas for API requests/responses and validation


# User schemas
class UserCreate(SQLModel, table=False):
    email: str = Field(max_length=255)
    password: str = Field(min_length=8, max_length=100)
    role: UserRole


class UserLogin(SQLModel, table=False):
    email: str = Field(max_length=255)
    password: str = Field(max_length=100)


# Customer schemas
class CustomerCreate(SQLModel, table=False):
    full_name: str = Field(max_length=200)
    phone_number: str = Field(max_length=20)
    default_address: Optional[str] = Field(default=None, max_length=500)


class CustomerUpdate(SQLModel, table=False):
    full_name: Optional[str] = Field(default=None, max_length=200)
    phone_number: Optional[str] = Field(default=None, max_length=20)
    default_address: Optional[str] = Field(default=None, max_length=500)


# Restaurant schemas
class RestaurantCreate(SQLModel, table=False):
    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    address: str = Field(max_length=500)
    phone_number: str = Field(max_length=20)
    cuisine_type: Optional[str] = Field(default=None, max_length=100)
    opening_hours: Optional[Dict[str, Any]] = Field(default={})
    delivery_fee: Decimal = Field(default=Decimal("0"), decimal_places=2, max_digits=10)
    minimum_order: Decimal = Field(default=Decimal("0"), decimal_places=2, max_digits=10)


class RestaurantUpdate(SQLModel, table=False):
    name: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    address: Optional[str] = Field(default=None, max_length=500)
    phone_number: Optional[str] = Field(default=None, max_length=20)
    cuisine_type: Optional[str] = Field(default=None, max_length=100)
    opening_hours: Optional[Dict[str, Any]] = Field(default=None)
    is_open: Optional[bool] = Field(default=None)
    delivery_fee: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=10)
    minimum_order: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=10)


# Driver schemas
class DriverCreate(SQLModel, table=False):
    full_name: str = Field(max_length=200)
    phone_number: str = Field(max_length=20)
    vehicle_type: str = Field(max_length=50)
    license_plate: str = Field(max_length=20)


class DriverUpdate(SQLModel, table=False):
    full_name: Optional[str] = Field(default=None, max_length=200)
    phone_number: Optional[str] = Field(default=None, max_length=20)
    vehicle_type: Optional[str] = Field(default=None, max_length=50)
    license_plate: Optional[str] = Field(default=None, max_length=20)
    is_available: Optional[bool] = Field(default=None)
    current_location: Optional[str] = Field(default=None, max_length=200)


# Menu item schemas
class MenuItemCreate(SQLModel, table=False):
    category_id: Optional[int] = Field(default=None)
    name: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    price: Decimal = Field(decimal_places=2, max_digits=10)
    image_url: Optional[str] = Field(default=None, max_length=500)
    preparation_time: Optional[int] = Field(default=None)
    ingredients: Optional[List[str]] = Field(default=[])
    nutritional_info: Optional[Dict[str, Any]] = Field(default={})


class MenuItemUpdate(SQLModel, table=False):
    category_id: Optional[int] = Field(default=None)
    name: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    price: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=10)
    image_url: Optional[str] = Field(default=None, max_length=500)
    is_available: Optional[bool] = Field(default=None)
    preparation_time: Optional[int] = Field(default=None)
    ingredients: Optional[List[str]] = Field(default=None)
    nutritional_info: Optional[Dict[str, Any]] = Field(default=None)


# Cart schemas
class CartItemCreate(SQLModel, table=False):
    menu_item_id: int
    quantity: int = Field(default=1, ge=1)
    special_instructions: Optional[str] = Field(default=None, max_length=500)


class CartItemUpdate(SQLModel, table=False):
    quantity: Optional[int] = Field(default=None, ge=1)
    special_instructions: Optional[str] = Field(default=None, max_length=500)


# Order schemas
class OrderCreate(SQLModel, table=False):
    restaurant_id: int
    delivery_address: str = Field(max_length=500)
    delivery_phone: str = Field(max_length=20)
    delivery_notes: Optional[str] = Field(default=None, max_length=500)
    promo_code: Optional[str] = Field(default=None, max_length=50)


class OrderStatusUpdate(SQLModel, table=False):
    status: OrderStatus
    notes: Optional[str] = Field(default=None, max_length=500)


# Promotion schemas
class PromotionCreate(SQLModel, table=False):
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    image_url: Optional[str] = Field(default=None, max_length=500)
    discount_type: str = Field(max_length=20)
    discount_value: Decimal = Field(decimal_places=2, max_digits=10)
    minimum_order: Decimal = Field(default=Decimal("0"), decimal_places=2, max_digits=10)
    promo_code: Optional[str] = Field(default=None, max_length=50)
    start_date: datetime
    end_date: datetime
    max_uses: Optional[int] = Field(default=None)


class PromotionUpdate(SQLModel, table=False):
    title: Optional[str] = Field(default=None, max_length=200)
    description: Optional[str] = Field(default=None, max_length=1000)
    image_url: Optional[str] = Field(default=None, max_length=500)
    discount_type: Optional[str] = Field(default=None, max_length=20)
    discount_value: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=10)
    minimum_order: Optional[Decimal] = Field(default=None, decimal_places=2, max_digits=10)
    promo_code: Optional[str] = Field(default=None, max_length=50)
    start_date: Optional[datetime] = Field(default=None)
    end_date: Optional[datetime] = Field(default=None)
    is_active: Optional[bool] = Field(default=None)
    max_uses: Optional[int] = Field(default=None)
