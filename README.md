# paymo-mcp

MCP server for [Paymo](https://paymoapp.com) — time tracking, task management, billing, and reporting.

Exposes the full Paymo REST API as MCP tools, consumible por agentes como **Claude Code** y **OpenCode** con `uvx` en **Linux, macOS y Windows**.

---

## Requisitos

- Python 3.10+
- [`uv`](https://github.com/astral-sh/uv) (gestor de paquetes, requerido)

---

## Instalación rápida

No requiere instalación global. El agente lo ejecuta directamente via `uvx`.

> **Importante:** usa siempre la URL Git completa `git+https://github.com/sistemasnegros/paymo-mcp.git` con `uvx --from`.
> La forma corta `github.com/sistemasnegros/paymo-mcp` puede ser interpretada por `uvx` como una ruta local y fallar al resolver el paquete.

---

## Configuración del agente

### Claude Code

En `~/.claude.json` o en el archivo de configuración del proyecto:

```json
{
  "mcpServers": {
    "paymo-mcp": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/sistemasnegros/paymo-mcp.git", "paymo-mcp", "--stdio"],
      "env": {
        "PAYMO_API_KEY": "{env:PAYMO_API_KEY}"
      }
    }
  }
}
```

### OpenCode

En `opencode.json` o según la configuración del workspace. OpenCode V2 define
los servidores dentro de `mcp.servers`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "servers": {
      "paymo-mcp": {
        "type": "local",
        "command": [
          "uvx",
          "--from",
          "git+https://github.com/sistemasnegros/paymo-mcp.git",
          "paymo-mcp"
        ],
        "environment": {
          "PAYMO_API_KEY": "{env:PAYMO_API_KEY}"
        }
      }
    }
  }
}
```

### Variables de entorno

| Variable | Descripción |
|---|---|
| `PAYMO_API_KEY` | Tu API key de Paymo. Obténla en [app.paymoapp.com](https://app.paymoapp.com) → Account → API |

---

## Variables de entorno opcionales

| Variable | Default | Descripción |
|---|---|---|
| `PAYMO_BASE_URL` | `https://app.paymoapp.com/api/` | Sobrescribe la base URL (útil para testing) |
| `PAYMO_TIMEOUT` | `30` | Timeout en segundos para cada request |

### Compatibilidad con OpenCode

El servidor usa `FastMCP` del SDK MCP Python v1. La dependencia está acotada a
`mcp<2` para que una instalación nueva con `uvx` no resuelva la API incompatible
de MCP SDK v2. Si el log muestra `No module named 'mcp.server.fastmcp'`, es un
fallo de arranque/dependencias, anterior a la autenticación y a cualquier
petición a Paymo. Verifica `opencode mcp list` y que OpenCode esté usando una
versión actualizada de este paquete.

---

## Tools disponibles

### Acceso

| Tool | Descripción |
|---|---|
| `verify_access` | Verifica que la API key es válida con `GET /me` |

---

### Time Entries (`/entries`)

| Tool | Método | Descripción |
|---|---|---|
| `list_entries` | GET | Lista entradas con filtros: task_id, project_id, user_id, rango de fechas |
| `get_entry` | GET | Una entrada por ID |
| `create_entry` | POST | Crea entrada con `task_id` + (`date`+`duration`) o (`start_time`+`end_time`) |
| `update_entry` | PUT | Actualiza duración o `end_time` |
| `delete_entry` | DELETE | Elimina una entrada |
| `start_timer` | POST | Inicia un timer (entrada sin `end_time`) |
| `stop_timer` | PUT | Detiene un timer agregando `end_time` |
| `list_running_timer` | GET | Lista el timer activo del usuario |

**Notas:**
- `duration` es en **segundos**: 3600 = 1 hora
- Un usuario solo puede tener un timer activo a la vez (409 si ya existe uno)

---

### Tasks (`/tasks`)

| Tool | Descripción |
|---|---|
| `list_tasks` | Lista tareas con filtros: project_id, tasklist_id, complete, user_id |
| `get_task` | Una tarea por ID |
| `create_task` | Crea tarea con `name` + (`tasklist_id` o `project_id`) |
| `update_task` | Actualiza nombre, descripción, usuarios, prioridad, due_date, status |
| `delete_task` | **Elimina tarea y todas sus time entries asociadas** |

---

### Projects y Task Lists

| Tool | Endpoint | Descripción |
|---|---|---|
| `list_projects` | GET /projects | Lista proyectos |
| `get_project` | GET /projects/{id} | Un proyecto |
| `list_tasklists` | GET /tasklists | Lista task lists, filtrable por project_id |
| `get_tasklist` | GET /tasklists/{id} | Una task list |

---

### Clients y Users

| Tool | Endpoint | Descripción |
|---|---|---|
| `list_clients` | GET /clients | Lista clientes (filtrable por nombre) |
| `get_client` | GET /clients/{id} | Un cliente |
| `list_users` | GET /users | Lista usuarios de la empresa |
| `get_user` | GET /users/{id} | Un usuario |
| `get_company` | GET /company | Datos de la empresa |

---

### Reports (`/reports`)

| Tool | Descripción |
|---|---|
| `list_reports` | Lista reportes, filtrable por tipo (static/live/temp) o usuario |
| `get_report` | Reporte completo con contenido (entries, tasks, etc.) |
| `create_report` | Crea reporte con configuración detallada |
| `update_report` | Actualiza un reporte existente |
| `delete_report` | Elimina un reporte |

**Tipos de reporte:**
- `static` — snapshot en el momento de creación
- `live` — regenerado cada vez que se consulta
- `temp` — no almacenado en Paymo

**date_interval:** `today`, `yesterday`, `this_month`, `last_month`, `this_week`, `last_week`, `this_year`, `last_year`, `all_time`

**Grupos de datos (include):** `days`, `clients`, `users`, `projects`, `tasklists`, `tasks`, `billed`, `entries`

---

### Subtasks (`/subtasks`)

| Tool | Descripción |
|---|---|
| `list_subtasks` | Lista subtareas (filtros: task_id, complete, user_id, project_id) |
| `get_subtask` | Una subtarea por ID |
| `create_subtask` | Crea subtarea con `name` + `task_id` |
| `update_subtask` | Actualiza nombre o marca completa |
| `delete_subtask` | Elimina subtarea |

---

### Milestones (`/milestones`)

| Tool | Descripción |
|---|---|
| `list_milestones` | Lista milestones (filtros: project_id, user_id, complete, due_date) |
| `get_milestone` | Un milestone por ID |
| `create_milestone` | Crea milestone con `name` + `project_id` + `due_date` |
| `update_milestone` | Actualiza milestone o marca completo |
| `complete_milestone` | Marca milestone como completado |
| `delete_milestone` | Elimina milestone |

---

### Activity Log (`/activity_log` — solo lectura)

| Tool | Descripción |
|---|---|
| `list_activity_log` | Lista entradas del log de actividad (filtros: user_id, project_id, task_id, action, fechas) |

---

### Files (`/files`)

| Tool | Descripción |
|---|---|
| `list_files` | Lista archivos por parent (`project_id`, `task_id`, `discussion_id` o `comment_id`) |
| `get_file` | Un archivo por ID |
| `upload_file` | Sube archivo vía `multipart/form-data`, con attach opcional |
| `update_file` | Renombra o actualiza descripción |
| `attach_file` | Adjunta archivo temporal usando `token` |
| `delete_file` | Elimina archivo |

---

### Discussions (`/discussions`)

| Tool | Descripción |
|---|---|
| `list_discussions` | Lista discusiones (filtros: project_id, user_id) |
| `get_discussion` | Una discusión por ID (include=files, include=thread.comments) |
| `create_discussion` | Crea discusión con `name` + `project_id` |
| `update_discussion` | Actualiza nombre o descripción |
| `delete_discussion` | **Elimina discusión y todos sus comentarios** |

---

### Invoices (`/invoices`)

| Tool | Descripción |
|---|---|
| `list_invoices` | Lista facturas (filtros: client_id, status, min_total) |
| `get_invoice` | Una factura (include=invoiceitems para líneas) |
| `create_invoice` | Crea factura con líneas/items |
| `update_invoice` | Actualiza factura o cambia status |
| `delete_invoice` | Elimina factura |
| `list_invoice_payments` | Lista pagos de una factura |
| `get_invoice_payment` | Un pago por ID |
| `create_invoice_payment` | Registra un pago |

**Statuses de factura:** `draft`, `sent`, `viewed`, `paid`, `void`

---

### Expenses (`/expenses`)

| Tool | Descripción |
|---|---|
| `list_expenses` | Lista gastos (filtros: client_id, project_id, user_id, invoiced, rango) |
| `get_expense` | Un gasto por ID |
| `create_expense` | Crea gasto |
| `update_expense` | Actualiza gasto o marca como facturado |
| `delete_expense` | Elimina gasto |

---

### Estimates (`/estimates`)

| Tool | Descripción |
|---|---|
| `list_estimates` | Lista presupuestos (filtros: client_id, status, min_total) |
| `get_estimate` | Un presupuesto (include=estimateitems para líneas) |
| `create_estimate` | Crea presupuesto |
| `update_estimate` | Actualiza presupuesto o cambia status |
| `delete_estimate` | Elimina presupuesto |

**Statuses:** `draft`, `sent`, `viewed`, `accepted`, `invoiced`, `void`

---

## Cross-platform

- **Linux** ✓ — `uvx` funciona directamente
- **macOS** ✓ — `uvx` funciona directamente  
- **Windows** ✓ — `uvx` funciona directamente en CMD/PowerShell

Python 3.10+ es el único requisito del sistema.

---

## Desarrollo

### Estructura del proyecto

```
paymo-mcp/
├── src/paymo_mcp/
│   ├── auth.py            # Lectura de PAYMO_API_KEY
│   ├── paymo_client.py    # HTTP client (requests + Basic Auth)
│   ├── server.py          # FastMCP server, registra todas las tools
│   └── tools/
│       ├── entries.py     # Time entries + timer
│       ├── tasks.py       # Tasks CRUD
│       ├── projects.py    # Projects, tasklists, clients, users, company
│       ├── reports.py     # Reports CRUD
│       ├── invoices.py    # Invoices + payments
│       ├── expenses.py    # Expenses CRUD
│       ├── estimates.py   # Estimates CRUD
│       ├── subtasks.py    # Subtasks CRUD
│       ├── milestones.py  # Milestones CRUD
│       ├── discussions.py # Discussions CRUD
│       ├── files.py       # Files upload/attach/list/delete
│       └── activity_log.py # Activity log (solo lectura)
├── pyproject.toml
├── README.md
├── LICENSE
└── .gitignore
```

### Test local

```bash
cd ~/dev/paymo-mcp
uv run paymo-mcp --help
```

### Build y publicación

```bash
uv build              # genera dist/
```

---

## Errores comunes

| Error | Causa |
|---|---|
| `Distribution not found at: file://.../github.com/sistemasnegros/paymo-mcp` | El comando usa `github.com/sistemasnegros/paymo-mcp`; cámbialo por `git+https://github.com/sistemasnegros/paymo-mcp.git` |
| `PAYMO_API_KEY environment variable is not set` | La variable no está definida en la config del agente |
| `409 Conflict` al start_timer | El usuario ya tiene un timer activo |
| `duration is in seconds` | Paymo espera segundos, no horas |
| DELETE task elimina time entries | Es comportamiento de la API de Paymo, no del MCP |

---

## Seguridad

- La API key se transmite solo via variables de entorno del proceso hijo
- Nunca se escribe en logs ni en disco
- HTTP Basic Auth (la key va como usuario, sin password visible en headers)

---

## Licencia

MIT — ver archivo `LICENSE`
