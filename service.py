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
    if isinstance(date_string, datetime):
        return date_string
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJzaGl2YW0uc3JpdmFzdGF2YUBub3Zvc3RhY2suY29tIiwgInVzZXJfaWQiOiAiMWIzZGE5MTY3Y2YzNGRkYzlhYWU1ZGExMzViNjQxYTIiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiU2hpdmFtMTEyMzQiLCAic2lnbnVwX3F1ZXN0aW9uIjogMywgInRva2VuX2xpbWl0IjogbnVsbCwgInRva2VuX3R5cGUiOiAiYWNjZXNzIiwgImV4cCI6IDE3ODI5ODMzMjYsICJleHBpcnlfdGltZSI6IDE3ODI5ODMzMjZ9VNQTZjLrd_3DlxILdUreb8elvrCl2SeWYsYW7yeH3Si29-7wG7e9mAJxB3b3miXXAchouFDPN6UaG8ZZvyZZCQ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_6912ccf83ba44dba8f11c5c4435f2e9e",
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

    secret_key = """4j65Lpw5MuA2f2rLpe9iIpHSXevL_JNF4652o5n5TTI="""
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


async def get_note_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.NoteTags)

    note_tags_all = query.all()
    note_tags_all = (
        [new_data.to_dict() for new_data in note_tags_all]
        if note_tags_all
        else note_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_all": note_tags_all},
    }
    return res


async def get_note_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteTags)
    query = query.filter(and_(models.NoteTags.id == id))

    note_tags_one = query.first()

    note_tags_one = (
        (
            note_tags_one.to_dict()
            if hasattr(note_tags_one, "to_dict")
            else vars(note_tags_one)
        )
        if note_tags_one
        else note_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_one": note_tags_one},
    }
    return res


async def get_note_notes(
    request: Request,
    db: Session,
):

    query = db.query(models.NoteNotes)

    note_notes_all = query.all()
    note_notes_all = (
        [new_data.to_dict() for new_data in note_notes_all]
        if note_notes_all
        else note_notes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notes_all": note_notes_all},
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


async def get_note_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.NoteUserProfiles)

    note_user_profiles_all = query.all()
    note_user_profiles_all = (
        [new_data.to_dict() for new_data in note_user_profiles_all]
        if note_user_profiles_all
        else note_user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_user_profiles_all": note_user_profiles_all},
    }
    return res


async def get_note_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteUserProfiles)
    query = query.filter(and_(models.NoteUserProfiles.id == id))

    note_user_profiles_one = query.first()

    note_user_profiles_one = (
        (
            note_user_profiles_one.to_dict()
            if hasattr(note_user_profiles_one, "to_dict")
            else vars(note_user_profiles_one)
        )
        if note_user_profiles_one
        else note_user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_user_profiles_one": note_user_profiles_one},
    }
    return res


async def post_note_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostNoteUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_note_user_profiles = models.NoteUserProfiles(**record_to_be_added)
    db.add(new_note_user_profiles)
    db.commit()
    db.refresh(new_note_user_profiles)
    note_user_profiles_inserted_record = new_note_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "note_user_profiles_inserted_record": note_user_profiles_inserted_record
        },
    }
    return res


async def get_note_note_tags(
    request: Request,
    db: Session,
):

    query = db.query(models.NoteNoteTags)

    note_note_tags_all = query.all()
    note_note_tags_all = (
        [new_data.to_dict() for new_data in note_note_tags_all]
        if note_note_tags_all
        else note_note_tags_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_note_tags_all": note_note_tags_all},
    }
    return res


async def get_note_note_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteNoteTags)
    query = query.filter(and_(models.NoteNoteTags.id == id))

    note_note_tags_one = query.first()

    note_note_tags_one = (
        (
            note_note_tags_one.to_dict()
            if hasattr(note_note_tags_one, "to_dict")
            else vars(note_note_tags_one)
        )
        if note_note_tags_one
        else note_note_tags_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_note_tags_one": note_note_tags_one},
    }
    return res


async def post_note_note_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostNoteNoteTags,
):
    note_id: Union[int, float] = raw_data.note_id
    tag_id: Union[int, float] = raw_data.tag_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tag_id": tag_id,
        "note_id": note_id,
        "created_at_dt": created_at_dt,
    }
    new_note_note_tags = models.NoteNoteTags(**record_to_be_added)
    db.add(new_note_note_tags)
    db.commit()
    db.refresh(new_note_note_tags)
    note_note_tags_inserted_record = new_note_note_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_note_tags_inserted_record": note_note_tags_inserted_record},
    }
    return res


async def put_note_note_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNoteNoteTagsId,
):
    id: str = raw_data.id
    note_id: Union[int, float] = raw_data.note_id
    tag_id: Union[int, float] = raw_data.tag_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NoteNoteTags)
    query = query.filter(and_(models.NoteNoteTags.id == id))
    note_note_tags_edited_record = query.first()

    if note_note_tags_edited_record:
        for key, value in {
            "id": id,
            "tag_id": tag_id,
            "note_id": note_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(note_note_tags_edited_record, key, value)

        db.commit()

        db.refresh(note_note_tags_edited_record)

        note_note_tags_edited_record = (
            note_note_tags_edited_record.to_dict()
            if hasattr(note_note_tags_edited_record, "to_dict")
            else vars(note_note_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_note_tags_edited_record": note_note_tags_edited_record},
    }
    return res


async def delete_note_note_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteNoteTags)
    query = query.filter(and_(models.NoteNoteTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        note_note_tags_deleted = record_to_delete.to_dict()
    else:
        note_note_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_note_tags_deleted": note_note_tags_deleted},
    }
    return res


async def post_note_tags(
    request: Request,
    db: Session,
    raw_data: schemas.PostNoteTags,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
    }
    new_note_tags = models.NoteTags(**record_to_be_added)
    db.add(new_note_tags)
    db.commit()
    db.refresh(new_note_tags)
    note_tags_inserted_record = new_note_tags.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_inserted_record": note_tags_inserted_record},
    }
    return res


async def put_note_tags_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNoteTagsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.NoteTags)
    query = query.filter(and_(models.NoteTags.id == id))
    note_tags_edited_record = query.first()

    if note_tags_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(note_tags_edited_record, key, value)

        db.commit()

        db.refresh(note_tags_edited_record)

        note_tags_edited_record = (
            note_tags_edited_record.to_dict()
            if hasattr(note_tags_edited_record, "to_dict")
            else vars(note_tags_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_edited_record": note_tags_edited_record},
    }
    return res


async def delete_note_tags_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteTags)
    query = query.filter(and_(models.NoteTags.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        note_tags_deleted = record_to_delete.to_dict()
    else:
        note_tags_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_tags_deleted": note_tags_deleted},
    }
    return res


async def get_note_notebooks(
    request: Request,
    db: Session,
):

    query = db.query(models.NoteNotebooks)

    note_notebooks_all = query.all()
    note_notebooks_all = (
        [new_data.to_dict() for new_data in note_notebooks_all]
        if note_notebooks_all
        else note_notebooks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notebooks_all": note_notebooks_all},
    }
    return res


async def put_note_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNoteUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    display_name: str = raw_data.display_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NoteUserProfiles)
    query = query.filter(and_(models.NoteUserProfiles.id == id))
    note_user_profiles_edited_record = query.first()

    if note_user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(note_user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(note_user_profiles_edited_record)

        note_user_profiles_edited_record = (
            note_user_profiles_edited_record.to_dict()
            if hasattr(note_user_profiles_edited_record, "to_dict")
            else vars(note_user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_user_profiles_edited_record": note_user_profiles_edited_record},
    }
    return res


async def get_note_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteNotes)
    query = query.filter(and_(models.NoteNotes.id == id))

    note_notes_one = query.first()

    note_notes_one = (
        (
            note_notes_one.to_dict()
            if hasattr(note_notes_one, "to_dict")
            else vars(note_notes_one)
        )
        if note_notes_one
        else note_notes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notes_one": note_notes_one},
    }
    return res


async def post_note_notes(
    request: Request,
    db: Session,
    raw_data: schemas.PostNoteNotes,
):
    user_id: Union[int, float] = raw_data.user_id
    notebook_id: Union[int, float] = raw_data.notebook_id
    title: str = raw_data.title
    body: str = raw_data.body
    is_pinned: Union[int, float] = raw_data.is_pinned
    is_favorite: Union[int, float] = raw_data.is_favorite
    is_deleted: Union[int, float] = raw_data.is_deleted
    deleted_at_dt: str = convert_to_datetime(raw_data.deleted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "body": body,
        "title": title,
        "user_id": user_id,
        "is_pinned": is_pinned,
        "is_deleted": is_deleted,
        "is_favorite": is_favorite,
        "notebook_id": notebook_id,
        "created_at_dt": created_at_dt,
        "deleted_at_dt": deleted_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_note_notes = models.NoteNotes(**record_to_be_added)
    db.add(new_note_notes)
    db.commit()
    db.refresh(new_note_notes)
    note_notes_inserted_record = new_note_notes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notes_inserted_record": note_notes_inserted_record},
    }
    return res


async def put_note_notes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNoteNotesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    notebook_id: Union[int, float] = raw_data.notebook_id
    title: str = raw_data.title
    body: str = raw_data.body
    is_pinned: Union[int, float] = raw_data.is_pinned
    is_favorite: Union[int, float] = raw_data.is_favorite
    is_deleted: Union[int, float] = raw_data.is_deleted
    deleted_at_dt: str = convert_to_datetime(raw_data.deleted_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NoteNotes)
    query = query.filter(and_(models.NoteNotes.id == id))
    note_notes_edited_record = query.first()

    if note_notes_edited_record:
        for key, value in {
            "id": id,
            "body": body,
            "title": title,
            "user_id": user_id,
            "is_pinned": is_pinned,
            "is_deleted": is_deleted,
            "is_favorite": is_favorite,
            "notebook_id": notebook_id,
            "created_at_dt": created_at_dt,
            "deleted_at_dt": deleted_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(note_notes_edited_record, key, value)

        db.commit()

        db.refresh(note_notes_edited_record)

        note_notes_edited_record = (
            note_notes_edited_record.to_dict()
            if hasattr(note_notes_edited_record, "to_dict")
            else vars(note_notes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notes_edited_record": note_notes_edited_record},
    }
    return res


async def delete_note_notes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteNotes)
    query = query.filter(and_(models.NoteNotes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        note_notes_deleted = record_to_delete.to_dict()
    else:
        note_notes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notes_deleted": note_notes_deleted},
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

    secret_key = """4j65Lpw5MuA2f2rLpe9iIpHSXevL_JNF4652o5n5TTI="""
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


async def get_note_notebooks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteNotebooks)
    query = query.filter(and_(models.NoteNotebooks.id == id))

    note_notebooks_one = query.first()

    note_notebooks_one = (
        (
            note_notebooks_one.to_dict()
            if hasattr(note_notebooks_one, "to_dict")
            else vars(note_notebooks_one)
        )
        if note_notebooks_one
        else note_notebooks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notebooks_one": note_notebooks_one},
    }
    return res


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


async def post_note_notebooks(
    request: Request,
    db: Session,
    raw_data: schemas.PostNoteNotebooks,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color: str = raw_data.color
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "color": color,
        "user_id": user_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_note_notebooks = models.NoteNotebooks(**record_to_be_added)
    db.add(new_note_notebooks)
    db.commit()
    db.refresh(new_note_notebooks)
    note_notebooks_inserted_record = new_note_notebooks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notebooks_inserted_record": note_notebooks_inserted_record},
    }
    return res


async def put_note_notebooks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutNoteNotebooksId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    color: str = raw_data.color
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.NoteNotebooks)
    query = query.filter(and_(models.NoteNotebooks.id == id))
    note_notebooks_edited_record = query.first()

    if note_notebooks_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "color": color,
            "user_id": user_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(note_notebooks_edited_record, key, value)

        db.commit()

        db.refresh(note_notebooks_edited_record)

        note_notebooks_edited_record = (
            note_notebooks_edited_record.to_dict()
            if hasattr(note_notebooks_edited_record, "to_dict")
            else vars(note_notebooks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notebooks_edited_record": note_notebooks_edited_record},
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


async def delete_note_notebooks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteNotebooks)
    query = query.filter(and_(models.NoteNotebooks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        note_notebooks_deleted = record_to_delete.to_dict()
    else:
        note_notebooks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_notebooks_deleted": note_notebooks_deleted},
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


async def delete_note_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.NoteUserProfiles)
    query = query.filter(and_(models.NoteUserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        note_user_profiles_deleted = record_to_delete.to_dict()
    else:
        note_user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"note_user_profiles_deleted": note_user_profiles_deleted},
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
            """4j65Lpw5MuA2f2rLpe9iIpHSXevL_JNF4652o5n5TTI=""",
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
