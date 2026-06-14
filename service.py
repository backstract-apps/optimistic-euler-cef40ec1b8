from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_brand_integrations(
    request: Request,
    db: Session,
):

    query = db.query(models.BrandIntegrations)

    brand_integrations_all = query.all()
    brand_integrations_all = (
        [new_data.to_dict() for new_data in brand_integrations_all]
        if brand_integrations_all
        else brand_integrations_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_integrations_all": brand_integrations_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """STYgUfaHo8kmEt89WmW4H9LsM6aWxz9yVaozqMvKKx8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """STYgUfaHo8kmEt89WmW4H9LsM6aWxz9yVaozqMvKKx8="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_brand_integrations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrandIntegrations)
    query = query.filter(and_(models.BrandIntegrations.id == id))

    brand_integrations_one = query.first()

    brand_integrations_one = (
        (
            brand_integrations_one.to_dict()
            if hasattr(brand_integrations_one, "to_dict")
            else vars(brand_integrations_one)
        )
        if brand_integrations_one
        else brand_integrations_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_integrations_one": brand_integrations_one},
    }
    return res


async def post_brand_integrations(
    request: Request,
    db: Session,
    raw_data: schemas.PostBrandIntegrations,
):
    brand_name: str = raw_data.brand_name
    contact_email: str = raw_data.contact_email
    api_key: str = raw_data.api_key
    widget_enabled: Union[int, float] = raw_data.widget_enabled
    subscription_tier: str = raw_data.subscription_tier
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "api_key": api_key,
        "brand_name": brand_name,
        "contact_email": contact_email,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "widget_enabled": widget_enabled,
        "subscription_tier": subscription_tier,
    }
    new_brand_integrations = models.BrandIntegrations(**record_to_be_added)
    db.add(new_brand_integrations)
    db.commit()
    db.refresh(new_brand_integrations)
    brand_integrations_inserted_record = new_brand_integrations.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "brand_integrations_inserted_record": brand_integrations_inserted_record
        },
    }
    return res


async def put_brand_integrations_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutBrandIntegrationsId,
):
    id: str = raw_data.id
    brand_name: str = raw_data.brand_name
    contact_email: str = raw_data.contact_email
    api_key: str = raw_data.api_key
    widget_enabled: Union[int, float] = raw_data.widget_enabled
    subscription_tier: str = raw_data.subscription_tier
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.BrandIntegrations)
    query = query.filter(and_(models.BrandIntegrations.id == id))
    brand_integrations_edited_record = query.first()

    if brand_integrations_edited_record:
        for key, value in {
            "id": id,
            "api_key": api_key,
            "brand_name": brand_name,
            "contact_email": contact_email,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "widget_enabled": widget_enabled,
            "subscription_tier": subscription_tier,
        }.items():
            setattr(brand_integrations_edited_record, key, value)

        db.commit()

        db.refresh(brand_integrations_edited_record)

        brand_integrations_edited_record = (
            brand_integrations_edited_record.to_dict()
            if hasattr(brand_integrations_edited_record, "to_dict")
            else vars(brand_integrations_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_integrations_edited_record": brand_integrations_edited_record},
    }
    return res


async def get_garments(
    request: Request,
    db: Session,
):

    query = db.query(models.Garments)

    garments_all = query.all()
    garments_all = (
        [new_data.to_dict() for new_data in garments_all]
        if garments_all
        else garments_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garments_all": garments_all},
    }
    return res


async def delete_brand_integrations_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.BrandIntegrations)
    query = query.filter(and_(models.BrandIntegrations.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        brand_integrations_deleted = record_to_delete.to_dict()
    else:
        brand_integrations_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"brand_integrations_deleted": brand_integrations_deleted},
    }
    return res


async def get_tryon_sessions(
    request: Request,
    db: Session,
):

    query = db.query(models.TryonSessions)

    tryon_sessions_all = query.all()
    tryon_sessions_all = (
        [new_data.to_dict() for new_data in tryon_sessions_all]
        if tryon_sessions_all
        else tryon_sessions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tryon_sessions_all": tryon_sessions_all},
    }
    return res


async def get_tryon_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TryonSessions)
    query = query.filter(and_(models.TryonSessions.id == id))

    tryon_sessions_one = query.first()

    tryon_sessions_one = (
        (
            tryon_sessions_one.to_dict()
            if hasattr(tryon_sessions_one, "to_dict")
            else vars(tryon_sessions_one)
        )
        if tryon_sessions_one
        else tryon_sessions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tryon_sessions_one": tryon_sessions_one},
    }
    return res


async def post_tryon_sessions(
    request: Request,
    db: Session,
    raw_data: schemas.PostTryonSessions,
):
    user_id: Union[int, float] = raw_data.user_id
    garment_id: Union[int, float] = raw_data.garment_id
    user_photo_url: str = raw_data.user_photo_url
    result_image_url: str = raw_data.result_image_url
    status: str = raw_data.status
    is_saved: Union[int, float] = raw_data.is_saved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "user_id": user_id,
        "is_saved": is_saved,
        "garment_id": garment_id,
        "created_at_dt": created_at_dt,
        "user_photo_url": user_photo_url,
        "result_image_url": result_image_url,
    }
    new_tryon_sessions = models.TryonSessions(**record_to_be_added)
    db.add(new_tryon_sessions)
    db.commit()
    db.refresh(new_tryon_sessions)
    tryon_sessions_inserted_record = new_tryon_sessions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tryon_sessions_inserted_record": tryon_sessions_inserted_record},
    }
    return res


async def put_tryon_sessions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutTryonSessionsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    garment_id: Union[int, float] = raw_data.garment_id
    user_photo_url: str = raw_data.user_photo_url
    result_image_url: str = raw_data.result_image_url
    status: str = raw_data.status
    is_saved: Union[int, float] = raw_data.is_saved
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.TryonSessions)
    query = query.filter(and_(models.TryonSessions.id == id))
    tryon_sessions_edited_record = query.first()

    if tryon_sessions_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "user_id": user_id,
            "is_saved": is_saved,
            "garment_id": garment_id,
            "created_at_dt": created_at_dt,
            "user_photo_url": user_photo_url,
            "result_image_url": result_image_url,
        }.items():
            setattr(tryon_sessions_edited_record, key, value)

        db.commit()

        db.refresh(tryon_sessions_edited_record)

        tryon_sessions_edited_record = (
            tryon_sessions_edited_record.to_dict()
            if hasattr(tryon_sessions_edited_record, "to_dict")
            else vars(tryon_sessions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tryon_sessions_edited_record": tryon_sessions_edited_record},
    }
    return res


async def delete_tryon_sessions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.TryonSessions)
    query = query.filter(and_(models.TryonSessions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        tryon_sessions_deleted = record_to_delete.to_dict()
    else:
        tryon_sessions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"tryon_sessions_deleted": tryon_sessions_deleted},
    }
    return res


async def get_garments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Garments)
    query = query.filter(and_(models.Garments.id == id))

    garments_one = query.first()

    garments_one = (
        (
            garments_one.to_dict()
            if hasattr(garments_one, "to_dict")
            else vars(garments_one)
        )
        if garments_one
        else garments_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garments_one": garments_one},
    }
    return res


async def post_garments(
    request: Request,
    db: Session,
    raw_data: schemas.PostGarments,
):
    name: str = raw_data.name
    brand: str = raw_data.brand
    category: str = raw_data.category
    color_tags: str = raw_data.color_tags
    size_range: str = raw_data.size_range
    image_url: str = raw_data.image_url
    thumbnail_url: str = raw_data.thumbnail_url
    price: float = raw_data.price
    external_product_url: str = raw_data.external_product_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "brand": brand,
        "price": price,
        "category": category,
        "image_url": image_url,
        "color_tags": color_tags,
        "size_range": size_range,
        "created_at_dt": created_at_dt,
        "thumbnail_url": thumbnail_url,
        "external_product_url": external_product_url,
    }
    new_garments = models.Garments(**record_to_be_added)
    db.add(new_garments)
    db.commit()
    db.refresh(new_garments)
    garments_inserted_record = new_garments.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garments_inserted_record": garments_inserted_record},
    }
    return res


async def put_garments_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGarmentsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    brand: str = raw_data.brand
    category: str = raw_data.category
    color_tags: str = raw_data.color_tags
    size_range: str = raw_data.size_range
    image_url: str = raw_data.image_url
    thumbnail_url: str = raw_data.thumbnail_url
    price: float = raw_data.price
    external_product_url: str = raw_data.external_product_url
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Garments)
    query = query.filter(and_(models.Garments.id == id))
    garments_edited_record = query.first()

    if garments_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "brand": brand,
            "price": price,
            "category": category,
            "image_url": image_url,
            "color_tags": color_tags,
            "size_range": size_range,
            "created_at_dt": created_at_dt,
            "thumbnail_url": thumbnail_url,
            "external_product_url": external_product_url,
        }.items():
            setattr(garments_edited_record, key, value)

        db.commit()

        db.refresh(garments_edited_record)

        garments_edited_record = (
            garments_edited_record.to_dict()
            if hasattr(garments_edited_record, "to_dict")
            else vars(garments_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garments_edited_record": garments_edited_record},
    }
    return res


async def delete_garments_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Garments)
    query = query.filter(and_(models.Garments.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        garments_deleted = record_to_delete.to_dict()
    else:
        garments_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garments_deleted": garments_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJwYXRlbHJhdmkuY29ubmVjdEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI4YjcyMGNiZjhmOTM0MTg1YTgzNmNiOTViNTlmNmIyOSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJSYXZpUGF0ZWwiLCAic2lnbnVwX3F1ZXN0aW9uIjogMCwgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODIwMTk5MDgsICJleHBpcnlfdGltZSI6IDE3ODIwMTk5MDh9sjk9UcLysSElFzCQtVyKFTv9qrEdeGPcH_1PHVHwhr_M2Ydj8D8mQDb6igBVN-4Qo5kqvxHEVuwjHAGA88l8BQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_09c9517db036402192a9842851f1eb8a",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def get_saved_wardrobes(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedWardrobes)

    saved_wardrobes_all = query.all()
    saved_wardrobes_all = (
        [new_data.to_dict() for new_data in saved_wardrobes_all]
        if saved_wardrobes_all
        else saved_wardrobes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_wardrobes_all": saved_wardrobes_all},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def get_saved_wardrobes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedWardrobes)
    query = query.filter(and_(models.SavedWardrobes.id == id))

    saved_wardrobes_one = query.first()

    saved_wardrobes_one = (
        (
            saved_wardrobes_one.to_dict()
            if hasattr(saved_wardrobes_one, "to_dict")
            else vars(saved_wardrobes_one)
        )
        if saved_wardrobes_one
        else saved_wardrobes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_wardrobes_one": saved_wardrobes_one},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def post_saved_wardrobes(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedWardrobes,
):
    user_id: Union[int, float] = raw_data.user_id
    garment_id: Union[int, float] = raw_data.garment_id
    notes: str = raw_data.notes
    saved_at_dt: str = convert_to_datetime(raw_data.saved_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "garment_id": garment_id,
        "saved_at_dt": saved_at_dt,
    }
    new_saved_wardrobes = models.SavedWardrobes(**record_to_be_added)
    db.add(new_saved_wardrobes)
    db.commit()
    db.refresh(new_saved_wardrobes)
    saved_wardrobes_inserted_record = new_saved_wardrobes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_wardrobes_inserted_record": saved_wardrobes_inserted_record},
    }
    return res


async def put_saved_wardrobes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedWardrobesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    garment_id: Union[int, float] = raw_data.garment_id
    notes: str = raw_data.notes
    saved_at_dt: str = convert_to_datetime(raw_data.saved_at_dt)

    query = db.query(models.SavedWardrobes)
    query = query.filter(and_(models.SavedWardrobes.id == id))
    saved_wardrobes_edited_record = query.first()

    if saved_wardrobes_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "garment_id": garment_id,
            "saved_at_dt": saved_at_dt,
        }.items():
            setattr(saved_wardrobes_edited_record, key, value)

        db.commit()

        db.refresh(saved_wardrobes_edited_record)

        saved_wardrobes_edited_record = (
            saved_wardrobes_edited_record.to_dict()
            if hasattr(saved_wardrobes_edited_record, "to_dict")
            else vars(saved_wardrobes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_wardrobes_edited_record": saved_wardrobes_edited_record},
    }
    return res


async def delete_saved_wardrobes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedWardrobes)
    query = query.filter(and_(models.SavedWardrobes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_wardrobes_deleted = record_to_delete.to_dict()
    else:
        saved_wardrobes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_wardrobes_deleted": saved_wardrobes_deleted},
    }
    return res


async def get_garment_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.GarmentCategories)

    garment_categories_all = query.all()
    garment_categories_all = (
        [new_data.to_dict() for new_data in garment_categories_all]
        if garment_categories_all
        else garment_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garment_categories_all": garment_categories_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    avatar_url: str = raw_data.avatar_url
    subscription_tier: str = raw_data.subscription_tier
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "avatar_url": avatar_url,
        "updated_at_dt": updated_at_dt,
        "subscription_tier": subscription_tier,
        "onboarding_completed": onboarding_completed,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    avatar_url: str = raw_data.avatar_url
    subscription_tier: str = raw_data.subscription_tier
    onboarding_completed: Union[int, float] = raw_data.onboarding_completed
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "avatar_url": avatar_url,
            "updated_at_dt": updated_at_dt,
            "subscription_tier": subscription_tier,
            "onboarding_completed": onboarding_completed,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_session_shares(
    request: Request,
    db: Session,
):

    query = db.query(models.SessionShares)

    session_shares_all = query.all()
    session_shares_all = (
        [new_data.to_dict() for new_data in session_shares_all]
        if session_shares_all
        else session_shares_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_shares_all": session_shares_all},
    }
    return res


async def get_session_shares_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionShares)
    query = query.filter(and_(models.SessionShares.id == id))

    session_shares_one = query.first()

    session_shares_one = (
        (
            session_shares_one.to_dict()
            if hasattr(session_shares_one, "to_dict")
            else vars(session_shares_one)
        )
        if session_shares_one
        else session_shares_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_shares_one": session_shares_one},
    }
    return res


async def post_session_shares(
    request: Request,
    db: Session,
    raw_data: schemas.PostSessionShares,
):
    session_id: Union[int, float] = raw_data.session_id
    share_token: str = raw_data.share_token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "session_id": session_id,
        "share_token": share_token,
        "created_at_dt": created_at_dt,
        "expires_at_dt": expires_at_dt,
    }
    new_session_shares = models.SessionShares(**record_to_be_added)
    db.add(new_session_shares)
    db.commit()
    db.refresh(new_session_shares)
    session_shares_inserted_record = new_session_shares.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_shares_inserted_record": session_shares_inserted_record},
    }
    return res


async def put_session_shares_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSessionSharesId,
):
    id: str = raw_data.id
    session_id: Union[int, float] = raw_data.session_id
    share_token: str = raw_data.share_token
    expires_at_dt: str = convert_to_datetime(raw_data.expires_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SessionShares)
    query = query.filter(and_(models.SessionShares.id == id))
    session_shares_edited_record = query.first()

    if session_shares_edited_record:
        for key, value in {
            "id": id,
            "session_id": session_id,
            "share_token": share_token,
            "created_at_dt": created_at_dt,
            "expires_at_dt": expires_at_dt,
        }.items():
            setattr(session_shares_edited_record, key, value)

        db.commit()

        db.refresh(session_shares_edited_record)

        session_shares_edited_record = (
            session_shares_edited_record.to_dict()
            if hasattr(session_shares_edited_record, "to_dict")
            else vars(session_shares_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_shares_edited_record": session_shares_edited_record},
    }
    return res


async def delete_session_shares_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SessionShares)
    query = query.filter(and_(models.SessionShares.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        session_shares_deleted = record_to_delete.to_dict()
    else:
        session_shares_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"session_shares_deleted": session_shares_deleted},
    }
    return res


async def get_garment_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GarmentCategories)
    query = query.filter(and_(models.GarmentCategories.id == id))

    garment_categories_one = query.first()

    garment_categories_one = (
        (
            garment_categories_one.to_dict()
            if hasattr(garment_categories_one, "to_dict")
            else vars(garment_categories_one)
        )
        if garment_categories_one
        else garment_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garment_categories_one": garment_categories_one},
    }
    return res


async def post_garment_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostGarmentCategories,
):
    slug: str = raw_data.slug
    label: str = raw_data.label
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "slug": slug,
        "label": label,
        "created_at_dt": created_at_dt,
        "display_order": display_order,
    }
    new_garment_categories = models.GarmentCategories(**record_to_be_added)
    db.add(new_garment_categories)
    db.commit()
    db.refresh(new_garment_categories)
    garment_categories_inserted_record = new_garment_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "garment_categories_inserted_record": garment_categories_inserted_record
        },
    }
    return res


async def put_garment_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGarmentCategoriesId,
):
    id: str = raw_data.id
    slug: str = raw_data.slug
    label: str = raw_data.label
    display_order: Union[int, float] = raw_data.display_order
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GarmentCategories)
    query = query.filter(and_(models.GarmentCategories.id == id))
    garment_categories_edited_record = query.first()

    if garment_categories_edited_record:
        for key, value in {
            "id": id,
            "slug": slug,
            "label": label,
            "created_at_dt": created_at_dt,
            "display_order": display_order,
        }.items():
            setattr(garment_categories_edited_record, key, value)

        db.commit()

        db.refresh(garment_categories_edited_record)

        garment_categories_edited_record = (
            garment_categories_edited_record.to_dict()
            if hasattr(garment_categories_edited_record, "to_dict")
            else vars(garment_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garment_categories_edited_record": garment_categories_edited_record},
    }
    return res


async def delete_garment_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GarmentCategories)
    query = query.filter(and_(models.GarmentCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        garment_categories_deleted = record_to_delete.to_dict()
    else:
        garment_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"garment_categories_deleted": garment_categories_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """STYgUfaHo8kmEt89WmW4H9LsM6aWxz9yVaozqMvKKx8=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
