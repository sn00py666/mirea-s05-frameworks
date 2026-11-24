"""Проверки JSON, ссылок и сохранности файла при ошибке записи."""

import json
from dataclasses import asdict

import pytest

import storage
from storage import (
    load_specialists, load_tickets, save_specialists,
    save_tickets, validate_links,
)


def test_round_trip(tmp_path, tickets, specialists):
    ticket_file, specialist_file = tmp_path / "t.json", tmp_path / "s.json"
    save_tickets(ticket_file, tickets)
    save_specialists(specialist_file, specialists)
    assert load_tickets(ticket_file) == tickets
    assert load_specialists(specialist_file) == specialists
    validate_links(load_tickets(ticket_file),
                   load_specialists(specialist_file))


def test_missing_files_are_empty(tmp_path):
    assert load_tickets(tmp_path / "missing.json") == []
    assert load_specialists(tmp_path / "missing.json") == {}


@pytest.mark.parametrize("text", ["{", "{}", "[1]", '[{"id": true}]'])
def test_invalid_json(tmp_path, text):
    path = tmp_path / "invalid.json"
    path.write_text(text)
    with pytest.raises(ValueError):
        load_tickets(path)
    assert path.read_text() == text


@pytest.mark.parametrize("field,value", [
    ("status", "unknown"), ("created_at", "2026-02-30T00:00:00"),
    ("priority", "low"), ("affected_users", -1),
    ("work_stopped", "false"), ("assigned_to", 1),
])
def test_bad_ticket_schema(tmp_path, tickets, field, value):
    setattr(tickets[0], field, value)
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps([asdict(item) for item in tickets]))
    with pytest.raises(ValueError):
        load_tickets(path)


def test_duplicate_identifiers(tmp_path, tickets):
    path = tmp_path / "duplicate.json"
    save_tickets(path, [tickets[0], tickets[0]])
    with pytest.raises(ValueError, match="Повторяющийся"):
        load_tickets(path)


def test_bad_cross_file_reference(tickets, specialists):
    tickets[0].assigned_to = 999
    tickets[0].status = "in_progress"
    with pytest.raises(ValueError, match="отсутствующего"):
        validate_links(tickets, specialists)


def test_write_failure_preserves_original(tmp_path, monkeypatch, tickets):
    path = tmp_path / "tickets.json"
    save_tickets(path, tickets)
    original = path.read_bytes()

    def fail_replace(source, destination):
        raise PermissionError("Нет доступа к файлу")

    monkeypatch.setattr(storage.os, "replace", fail_replace)
    with pytest.raises(PermissionError):
        save_tickets(path, [])
    assert path.read_bytes() == original
    assert not list(tmp_path.glob("*.tmp"))
