# Desktop Control MCP для Antigravity CLI

Локальный Python-сервер даёт агенту доступ к рабочему столу Windows 11 через MCP по stdio. Его устанавливают на тот компьютер, которым нужно управлять.

[![Antigravity получает запрос в PowerShell и вводит заметку в Блокноте](docs/antigravity.gif)](docs/antigravity.mp4)

Запись рабочего стола Windows. Пользовательский запрос в PowerShell просит Antigravity ввести заметку в Блокноте. В кадре видно, как в открытом документе появляется текст «Купить кофе и забрать велосипед». Ожидание между действиями сокращено. [Открыть версию MP4](docs/antigravity.mp4).

[Отдельная демонстрация тестового клиента (MP4)](docs/demo.mp4). В записи тестовый MCP-клиент подключается к серверу, получает список инструментов, находит своё окно и запрашивает его снимок с координатной сеткой.

## Установка и запуск с Antigravity

Потребуются Windows 11, Python 3.11+ и установленная команда `agy.exe`. Откройте PowerShell.

```powershell
git clone https://github.com/Daigren/desktop-control-mcp.git
cd desktop-control-mcp
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
$python = (Resolve-Path .\.venv\Scripts\python.exe).Path
agy.exe mcp add windows-desktop -- $python -m desktop_mcp.main
agy.exe mcp list
agy.exe
```

Первый запрос агенту: «Вызови get_screen_info, назови разрешение основного монитора и текущие координаты курсора». Сервер работает с правами пользователя, запустившего CLI.

## Инструменты

| Назначение | Команды |
| --- | --- |
| Экран и координаты | `get_screen_info`, `take_screenshot` |
| Мышь | `mouse_move`, `mouse_click`, `mouse_drag`, `mouse_scroll` |
| Клавиатура | `keyboard_type`, `keyboard_press`, `keyboard_hotkey` |
| Окна и доступность | `list_windows`, `focus_window`, `window_action`, `get_active_window_ui_tree` |
| Буфер и ожидание | `get_clipboard`, `set_clipboard`, `wait` |

## Проверка установки

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

## Настройка других MCP-клиентов
В настройках MCP вашего CLI добавьте запись ниже. Подставьте абсолютный путь к интерпретатору виртуального окружения, используя прямые косые черты. Формат подходит для файла проекта Claude Code `.mcp.json` и клиентов с секцией `mcpServers`.

```json
{
  "mcpServers": {
    "windows-desktop": {
      "command": "C:/Tools/desktop-control-mcp/.venv/Scripts/python.exe",
      "args": ["-m", "desktop_mcp.main"]
    }
  }
}
```

Клиент запускает сервер сам. Для первой проверки вызовите `get_screen_info`, затем `take_screenshot` с `draw_grid=true`. Мониторы нумеруются с 1. Координаты области и подписи сетки заданы в физических пикселях рабочего стола. Для точки на уменьшенной картинке используйте `x = region.left + image_x / scale_x` и аналогично для y.

**Ctrl + Alt + Shift + Esc** завершает процесс. Для прерывания операции PyAutoGUI переместите курсор в левый верхний угол основного дисплея. Проверка срабатывает при очередном вызове PyAutoGUI. Сервер получает доступ к экрану, вводу и буферу текущего пользователя. Подключайте его к доверенному локальному клиенту. Заблокированный сеанс и защищённый рабочий стол UAC находятся за пределами обычного рабочего стола.