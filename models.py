from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class BrandIntegrations(Base):
    __tablename__ = "brand_integrations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    brand_name = Column(String)
    contact_email = Column(String)
    api_key = Column(String)
    widget_enabled = Column(Integer)
    subscription_tier = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GarmentCategories(Base):
    __tablename__ = "garment_categories"

    id = Column(Integer, primary_key=True, autoincrement=True)
    slug = Column(String)
    label = Column(String)
    display_order = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Garments(Base):
    __tablename__ = "garments"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    brand = Column(String, nullable=True)
    category = Column(String)
    color_tags = Column(String, nullable=True)
    size_range = Column(String, nullable=True)
    image_url = Column(String)
    thumbnail_url = Column(String, nullable=True)
    price = Column(Float, nullable=True)
    external_product_url = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedWardrobes(Base):
    __tablename__ = "saved_wardrobes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    garment_id = Column(Integer)
    notes = Column(String, nullable=True)
    saved_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SessionShares(Base):
    __tablename__ = "session_shares"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer)
    share_token = Column(String)
    expires_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class TryonSessions(Base):
    __tablename__ = "tryon_sessions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    garment_id = Column(Integer)
    user_photo_url = Column(String)
    result_image_url = Column(String, nullable=True)
    status = Column(String)
    is_saved = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UserProfiles(Base):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    avatar_url = Column(String, nullable=True)
    subscription_tier = Column(String)
    onboarding_completed = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


