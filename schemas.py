from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class NoteNoteTags(BaseModel):
    note_id: int
    tag_id: int
    created_at_dt: Optional[Any]=None


class ReadNoteNoteTags(BaseModel):
    note_id: int
    tag_id: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NoteNotebooks(BaseModel):
    user_id: int
    name: str
    color: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNoteNotebooks(BaseModel):
    user_id: int
    name: str
    color: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NoteNotes(BaseModel):
    user_id: int
    notebook_id: Optional[Union[int, float]]=None
    title: str
    body: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    is_favorite: Optional[Union[int, float]]=None
    is_deleted: Optional[Union[int, float]]=None
    deleted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNoteNotes(BaseModel):
    user_id: int
    notebook_id: Optional[Union[int, float]]=None
    title: str
    body: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    is_favorite: Optional[Union[int, float]]=None
    is_deleted: Optional[Union[int, float]]=None
    deleted_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NoteTags(BaseModel):
    user_id: int
    name: str
    created_at_dt: Optional[Any]=None


class ReadNoteTags(BaseModel):
    user_id: int
    name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class NoteUserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadNoteUserProfiles(BaseModel):
    user_id: int
    display_name: Optional[str]=None
    created_at_dt: Optional[Any]=None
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



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostNoteUserProfiles(BaseModel):
    user_id: int = Field(...)
    display_name: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNoteNoteTags(BaseModel):
    note_id: Union[int, float] = Field(...)
    tag_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNoteNoteTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    note_id: Union[int, float] = Field(...)
    tag_id: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNoteTags(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNoteTagsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=50)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNoteUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    display_name: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNoteNotes(BaseModel):
    user_id: Union[int, float] = Field(...)
    notebook_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    is_favorite: Optional[Union[int, float]]=None
    is_deleted: Optional[Union[int, float]]=None
    deleted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNoteNotesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    notebook_id: Optional[Union[int, float]]=None
    title: str = Field(..., max_length=255)
    body: Optional[str]=None
    is_pinned: Optional[Union[int, float]]=None
    is_favorite: Optional[Union[int, float]]=None
    is_deleted: Optional[Union[int, float]]=None
    deleted_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostNoteNotebooks(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    color: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutNoteNotebooksId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=255)
    color: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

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



# Query Parameter Validation Schemas

class GetNoteTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_note_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNoteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_note_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNoteNoteTagsIdQueryParams(BaseModel):
    """Query parameter validation for get_note_note_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNoteNoteTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_note_note_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNoteTagsIdQueryParams(BaseModel):
    """Query parameter validation for delete_note_tags_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNoteNotesIdQueryParams(BaseModel):
    """Query parameter validation for get_note_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNoteNotesIdQueryParams(BaseModel):
    """Query parameter validation for delete_note_notes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetNoteNotebooksIdQueryParams(BaseModel):
    """Query parameter validation for get_note_notebooks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNoteNotebooksIdQueryParams(BaseModel):
    """Query parameter validation for delete_note_notebooks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteNoteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_note_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
