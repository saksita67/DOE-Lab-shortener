"""fixture ที่ใช้ร่วมกันในทุกไฟล์ test (pytest อ่านไฟล์นี้ให้อัตโนมัติ)

fixture คือ "ของที่เตรียมไว้ให้ test" เช่น ฐานข้อมูลเปล่า หรือ client สำหรับยิง HTTP
test ตัวไหนอยากได้ก็แค่ใส่ชื่อ fixture เป็นพารามิเตอร์ pytest จะสร้างให้ใหม่ทุก test
"""

import os

# app/main.py สร้างแอปตั้งแต่ตอน import (บรรทัด app = create_app())
# ตั้งค่าไว้ก่อน import เพื่อไม่ให้ test ไปสร้างไฟล์ links.db ในโฟลเดอร์โค้ด
os.environ["DATABASE_PATH"] = ":memory:"
os.environ["LOG_LEVEL"] = "WARNING"

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.repository import SQLiteLinkRepository
from app.service import LinkService

BASE_URL = "https://sho.rt"


@pytest.fixture
def repo(tmp_path):
    """repository ที่ใช้ไฟล์ SQLite ชั่วคราว (tmp_path) pytest ลบทิ้งให้เอง"""
    return SQLiteLinkRepository(str(tmp_path / "test.db"))


@pytest.fixture
def service(repo):
    """service ตัวจริงที่ต่อกับ repository ชั่วคราว"""
    return LinkService(repo, BASE_URL)


@pytest.fixture
def client(tmp_path, monkeypatch):
    """TestClient ยิง HTTP เข้าแอปได้โดยไม่ต้องเปิดพอร์ตจริง"""
    monkeypatch.setenv("BASE_URL", BASE_URL)
    monkeypatch.setenv("DATABASE_PATH", str(tmp_path / "api.db"))
    with TestClient(create_app()) as c:
        yield c
