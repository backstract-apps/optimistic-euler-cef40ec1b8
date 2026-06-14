from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class BrandIntegrations(BaseModel):
    brand_name: str
    contact_email: str
    api_key: str
    widget_enabled: int
    subscription_tier: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadBrandIntegrations(BaseModel):
    brand_name: str
    contact_email: str
    api_key: str
    widget_enabled: int
    subscription_tier: str
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GarmentCategories(BaseModel):
    slug: str
    label: str
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadGarmentCategories(BaseModel):
    slug: str
    label: str
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Garments(BaseModel):
    name: str
    brand: Optional[str]=None
    category: str
    color_tags: Optional[str]=None
    size_range: Optional[str]=None
    image_url: str
    thumbnail_url: Optional[str]=None
    price: Optional[float]=None
    external_product_url: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadGarments(BaseModel):
    name: str
    brand: Optional[str]=None
    category: str
    color_tags: Optional[str]=None
    size_range: Optional[str]=None
    image_url: str
    thumbnail_url: Optional[str]=None
    price: Optional[float]=None
    external_product_url: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedWardrobes(BaseModel):
    user_id: int
    garment_id: int
    notes: Optional[str]=None
    saved_at_dt: Optional[Any]=None


class ReadSavedWardrobes(BaseModel):
    user_id: int
    garment_id: int
    notes: Optional[str]=None
    saved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SessionShares(BaseModel):
    session_id: int
    share_token: str
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadSessionShares(BaseModel):
    session_id: int
    share_token: str
    expires_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class TryonSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    garment_id: int
    user_photo_url: str
    result_image_url: Optional[str]=None
    status: str
    is_saved: int
    created_at_dt: Optional[Any]=None


class ReadTryonSessions(BaseModel):
    user_id: Optional[Union[int, float]]=None
    garment_id: int
    user_photo_url: str
    result_image_url: Optional[str]=None
    status: str
    is_saved: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    avatar_url: Optional[str]=None
    subscription_tier: str
    onboarding_completed: int
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    avatar_url: Optional[str]=None
    subscription_tier: str
    onboarding_completed: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostBrandIntegrations(BaseModel):
    brand_name: str = Field(..., max_length=150)
    contact_email: str = Field(..., max_length=255)
    api_key: str = Field(..., max_length=255)
    widget_enabled: int = Field(...)
    subscription_tier: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutBrandIntegrationsId(BaseModel):
    id: str = Field(..., max_length=100)
    brand_name: str = Field(..., max_length=150)
    contact_email: str = Field(..., max_length=255)
    api_key: str = Field(..., max_length=255)
    widget_enabled: int = Field(...)
    subscription_tier: str = Field(..., max_length=20)
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostTryonSessions(BaseModel):
    user_id: Optional[int]=None
    garment_id: int = Field(...)
    user_photo_url: str = Field(..., max_length=100)
    result_image_url: Optional[str]=None
    status: str = Field(..., max_length=20)
    is_saved: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutTryonSessionsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[int]=None
    garment_id: int = Field(...)
    user_photo_url: str = Field(..., max_length=100)
    result_image_url: Optional[str]=None
    status: str = Field(..., max_length=20)
    is_saved: int = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGarments(BaseModel):
    name: str = Field(..., max_length=255)
    brand: Optional[str]=None
    category: str = Field(..., max_length=50)
    color_tags: Optional[str]=None
    size_range: Optional[str]=None
    image_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    price: Optional[Any]=None
    external_product_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGarmentsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    brand: Optional[str]=None
    category: str = Field(..., max_length=50)
    color_tags: Optional[str]=None
    size_range: Optional[str]=None
    image_url: str = Field(..., max_length=100)
    thumbnail_url: Optional[str]=None
    price: Optional[Any]=None
    external_product_url: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedWardrobes(BaseModel):
    user_id: Union[int, float] = Field(...)
    garment_id: Union[int, float] = Field(...)
    notes: Optional[str]=None
    saved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedWardrobesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    garment_id: Union[int, float] = Field(...)
    notes: Optional[str]=None
    saved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    avatar_url: Optional[str]=None
    subscription_tier: str = Field(..., max_length=20)
    onboarding_completed: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    avatar_url: Optional[str]=None
    subscription_tier: str = Field(..., max_length=20)
    onboarding_completed: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSessionShares(BaseModel):
    session_id: Union[int, float] = Field(...)
    share_token: str = Field(..., max_length=255)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSessionSharesId(BaseModel):
    id: str = Field(..., max_length=100)
    session_id: Union[int, float] = Field(...)
    share_token: str = Field(..., max_length=255)
    expires_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGarmentCategories(BaseModel):
    slug: str = Field(..., max_length=50)
    label: str = Field(..., max_length=100)
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGarmentCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    slug: str = Field(..., max_length=50)
    label: str = Field(..., max_length=100)
    display_order: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetBrandIntegrationsIdQueryParams(BaseModel):
    """Query parameter validation for get_brand_integrations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteBrandIntegrationsIdQueryParams(BaseModel):
    """Query parameter validation for delete_brand_integrations_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetTryonSessionsIdQueryParams(BaseModel):
    """Query parameter validation for get_tryon_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteTryonSessionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_tryon_sessions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGarmentsIdQueryParams(BaseModel):
    """Query parameter validation for get_garments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGarmentsIdQueryParams(BaseModel):
    """Query parameter validation for delete_garments_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedWardrobesIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_wardrobes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedWardrobesIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_wardrobes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSessionSharesIdQueryParams(BaseModel):
    """Query parameter validation for get_session_shares_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSessionSharesIdQueryParams(BaseModel):
    """Query parameter validation for delete_session_shares_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGarmentCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_garment_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGarmentCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_garment_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
