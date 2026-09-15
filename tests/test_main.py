"""Сквозная проверка всех пунктов меню и ошибок интерфейса."""

import main
from storage import load_specialists, load_tickets, save_specialists
from storage import save_tickets


def feed(monkeypatch, values):
    iterator = iter(values)
    monkeypatch.setattr("builtins.input", lambda prompt="": next(iterator))


def test_all_menu_items(tmp_path, monkeypatch, capsys, tickets, specialists):
    save_tickets(tmp_path / "tickets.json", tickets)
    save_specialists(tmp_path / "specialists.json", specialists)
    feed(monkeypatch, [
        "1", "3", "ПРИНТЕР", "4", "new", "medium", "5",
        "6", "Новый техник", "hardware,software", "2",
        "7", "hardware", "8", "1", "1", "9", "1", "10", "2",
        "2", "Не работает мышь", "Курсор не перемещается на экране",
        "hardware", "1", "нет", "11", "12", "2026-09-15",
        "13", "техник", "0",
    ])
    assert main.run_menu(tmp_path) == 0
    restored = load_tickets(tmp_path / "tickets.json")
    assert [item["status"] for item in restored] == [
        "resolved", "cancelled", "new"]
    assert len(load_specialists(tmp_path / "specialists.json")) == 3
    output = capsys.readouterr().out
    assert "Заявка #3 зарегистрирована" in output
    assert "Заявка решена" in output
    assert "total: 3" in output
    feed(monkeypatch, ["1", "0"])
    assert main.run_menu(tmp_path) == 0
    assert "Не работает мышь" in capsys.readouterr().out


def test_bad_input_recovers(tmp_path, monkeypatch, capsys):
    feed(monkeypatch, [
        "unknown", "2", "Тема заявки", "Описание неисправности",
        "wrong", "hardware", "abc", "-1", "0", "maybe", "нет",
        "12", "2026-02-30", "2026-09-15", "8", "999", "1", "0",
    ])
    assert main.run_menu(tmp_path) == 0
    assert len(load_tickets(tmp_path / "tickets.json")) == 1
    output = capsys.readouterr().out
    assert "Ошибка ввода" in output
    assert "Заявка не найдена" in output


def test_corrupt_storage_does_not_get_overwritten(tmp_path, capsys):
    path = tmp_path / "tickets.json"
    path.write_text("{bad")
    assert main.run_menu(tmp_path) == 1
    assert "Ошибка загрузки" in capsys.readouterr().out
    assert path.read_text() == "{bad"


def test_menu_write_error_does_not_change_memory(
    tmp_path, monkeypatch, capsys,
):
    def fail_save(*args):
        raise PermissionError("Тест отказа записи")

    monkeypatch.setattr(main, "save_tickets", fail_save)
    feed(monkeypatch, ["2", "Принтер", "Не печатает документы",
                       "hardware", "1", "нет", "1", "0"])
    assert main.run_menu(tmp_path) == 0
    output = capsys.readouterr().out
    assert "Изменение не сохранено" in output
    assert "Заявок нет" in output
    assert not (tmp_path / "tickets.json").exists()


def test_eof_exits_cleanly(tmp_path, monkeypatch, capsys):
    def end_input(prompt):
        raise EOFError

    monkeypatch.setattr("builtins.input", end_input)
    assert main.run_menu(tmp_path) == 0
    assert "Ввод завершен" in capsys.readouterr().out
