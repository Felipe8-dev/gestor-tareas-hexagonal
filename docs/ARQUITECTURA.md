# Arquitectura — TaskFlow

## 1. Problema seleccionado

**Gestión de tareas y proyectos (tipo Kanban/To-Do colaborativo).** Un
usuario autenticado crea proyectos, agrega tareas a cada proyecto y
mueve cada tarea por un ciclo de vida (`TODO → IN_PROGRESS → DONE →
ARCHIVED`) con reglas de negocio claras sobre qué transiciones son
válidas. Es un dominio con reglas suficientemente ricas (invariantes de
estado, asignación, notificación al completar) para justificar separar
el núcleo de negocio de los detalles técnicos, que es precisamente lo
que resuelve la arquitectura hexagonal.

## 2. Arquitectura Hexagonal (Puertos y Adaptadores)

```
                         ┌─────────────────────────────────────────┐
                         │          INFRAESTRUCTURA (adaptadores)   │
                         │                                           │
   HTTP (Angular) ─────▶ │  api/views.py  ──┐                        │
                         │                   │                       │
                         │           ┌───────▼────────┐              │
                         │           │  APPLICATION    │              │
                         │           │   (casos de uso)│              │
                         │           └───────┬────────┘              │
                         │                   │ depende de             │
                         │           ┌───────▼────────┐              │
                         │           │     DOMAIN       │              │
                         │           │ entidades, reglas,│              │
                         │           │ puertos (ABC)     │              │
                         │           └───────┬────────┘              │
                         │                   │ implementado por       │
                         │     ┌─────────────┼──────────────┐        │
                         │     ▼             ▼              ▼        │
                         │ Django ORM   ConsoleNotifier  EmailNotifier│
                         │ (Postgres)                                │
                         └─────────────────────────────────────────┘
```

- **`apps/tasks/domain/`** — Entidades (`entities.py`), excepciones
  (`exceptions.py`) y **puertos** (`ports.py`, interfaces `ABC`). Cero
  imports de Django: se puede probar con `pytest` puro (ver
  `apps/tasks/tests/test_domain.py`), sin base de datos ni settings de
  Django.
- **`apps/tasks/application/`** — Casos de uso (`use_cases/`), uno por
  operación de negocio (`CreateTaskUseCase`, `ChangeTaskStatusUseCase`,
  etc.), y DTOs (`dtos.py`) que delimitan la frontera de entrada/salida.
  Cada caso de uso recibe sus dependencias (puertos) por constructor.
- **`apps/tasks/infrastructure/`** — Adaptadores concretos:
  - `persistence/` — Modelos Django ORM y repositorios que los implementan
    contra los puertos del dominio.
  - `notifications/` — Adaptadores de notificación (consola, email).
  - `api/` — Adaptador "driving": serializers + views de DRF que traducen
    HTTP ↔ casos de uso.
- **`apps/tasks/container.py`** — *Composition root*: el único módulo que
  conoce tanto los puertos como sus implementaciones concretas, y las ata.

El **frontend Angular** replica el mismo patrón para mantener consistencia
en todo el stack (ver §4): los componentes dependen de clases abstractas
(`core/ports/project-gateway.ts`, `core/ports/task-gateway.ts`), no de la
implementación HTTP concreta (`core/adapters/http-*-gateway.ts`), que se
inyecta en `app.config.ts`.

La autenticación (`apps/users/`) se trató deliberadamente **sin** esta
separación completa: es un *supporting concern* (solo hay una forma real
de autenticar contra esta API) y no el problema de negocio que se pidió
resolver con arquitectura hexagonal, así que se implementó con DRF +
`User` de Django directamente. Esto evita abstraer algo que no tiene más
de una implementación razonable.

## 3. Principios SOLID (con evidencia en el código)

| Principio | Dónde se aplica | Evidencia |
|---|---|---|
| **S**ingle Responsibility | Cada caso de uso hace una sola cosa | `apps/tasks/application/use_cases/task_use_cases.py:14,34,42,65,78` — `CreateTaskUseCase`, `ListProjectTasksUseCase`, `ChangeTaskStatusUseCase`, `AssignTaskUseCase`, `DeleteTaskUseCase` son clases separadas en vez de un único "TaskService" con todos los métodos |
| **O**pen/Closed | Canal de notificación extensible sin tocar el caso de uso | `apps/tasks/domain/ports.py:73` define `NotificationPort`; `apps/tasks/infrastructure/notifications/console_notifier.py:9` y `email_notifier.py:8` son dos implementaciones intercambiables. `ChangeTaskStatusUseCase` (`task_use_cases.py:42-63`) nunca cambia al agregar un canal nuevo |
| **L**iskov Substitution | Repositorios Django ORM son sustituibles por *fakes* en memoria | `apps/tasks/infrastructure/persistence/repositories.py` (`DjangoTaskRepository`) y `apps/tasks/tests/fakes.py` (`FakeTaskRepository`) implementan el mismo contrato `TaskRepository`; los casos de uso funcionan igual con cualquiera (ver `test_use_cases.py`, que corre sin base de datos) |
| **I**nterface Segregation | Puertos divididos en lector/escritor | `apps/tasks/domain/ports.py:21,31,45,59` — `ProjectReader`/`ProjectWriter` y `TaskReader`/`TaskWriter` están separados; un consumidor de solo lectura no depende de métodos de escritura que nunca usará |
| **D**ependency Inversion | Casos de uso dependen de abstracciones, no de Django | Todo `apps/tasks/application/use_cases/*.py` importa de `apps.tasks.domain.ports`, nunca de `infrastructure.persistence`. El enlace concreto ocurre solo en `apps/tasks/container.py:46-49` |

En el frontend, el mismo DIP se aplica vía inyección de dependencias de
Angular: `app.config.ts` registra `{ provide: ProjectGateway, useClass:
HttpProjectGateway }`, así que todo componente que inyecta `ProjectGateway`
(p. ej. `project-list.component.ts`) nunca sabe que la implementación es
HTTP.

## 4. Código limpio

- **Nombres que explican intención**: `ChangeTaskStatusUseCase`,
  `InvalidTaskTransitionError`, `_run_use_case` — se evitan nombres
  genéricos como `Service`, `Manager` o `Helper`.
- **Funciones pequeñas, una responsabilidad**: cada método `execute()` de
  un caso de uso tiene entre 3 y 10 líneas.
- **Sin comentarios redundantes**: el código no explica *qué* hace (eso ya
  lo dicen los nombres); los pocos comentarios que existen explican *por
  qué* (p. ej. por qué la autenticación no sigue el patrón hexagonal
  completo, en `apps/users/serializers.py:1-4`).
- **Reglas de negocio encapsuladas, no "entidades anémicas"**: `Task` no
  expone `status` para que lo cambie cualquiera; expone `change_status()`
  (`entities.py:68-78`), que es la única vía para mutar el estado y la que
  garantiza el invariante.
- **DTOs explícitos en los límites**: los casos de uso no reciben ni
  devuelven modelos de Django ni `dict` crudos de request.data, sino
  dataclasses tipadas (`apps/tasks/application/dtos.py`).

## 5. Refactorización (evidencia)

El repositorio conserva el historial de Git como evidencia real de
refactorización, no solo una narrativa:

- **Commit `dff9900`** — implementación inicial. `TaskStatusView.patch` y
  `TaskAssignmentView.patch` repetían el mismo bloque:
  ```python
  try:
      task = container....execute(...)
  except EntityNotFoundError as exc:
      return Response({"detail": str(exc)}, status=404)
  except DomainError as exc:
      return Response({"detail": str(exc)}, status=400)
  ```
  duplicado también (parcialmente) en `ProjectDetailView.get` y
  `ProjectTaskListCreateView.post`.
- **Commit `2ccfee9`** — refactor: se extrajo `_run_use_case()`
  (`apps/tasks/infrastructure/api/views.py:64-79`), que ejecuta el caso de
  uso y traduce las excepciones de dominio a una respuesta HTTP una sola
  vez. Las 4 vistas afectadas (`views.py:108,130,153,174`) quedaron en una
  línea cada una. El comportamiento observable se verificó sin cambios
  (pruebas de dominio/casos de uso + *smoke tests* manuales de los
  endpoints de error con `curl`, documentados en el mensaje del commit).

Ver `git log --oneline` para el historial completo.

## 6. Decisiones de diseño relevantes

- **PostgreSQL vía Docker** (`docker-compose.yml`) para desarrollo, con
  SQLite como *fallback* opcional (`USE_SQLITE=True`) solo para pruebas
  rápidas sin dependencias externas — nunca para producción.
- **JWT (SimpleJWT)** en vez de sesiones, porque el frontend es una SPA
  separada (Angular) que consume la API desde otro origen.
- **Composition root único** (`container.py`) en vez de un framework de
  inyección de dependencias de terceros: para el tamaño de este proyecto,
  funciones factory simples son más legibles y no añaden una dependencia
  más.
