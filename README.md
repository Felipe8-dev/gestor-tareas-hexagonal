# TaskFlow — Gestión de Tareas (Arquitectura Hexagonal)

Aplicación web full-stack de gestión de tareas/proyectos (estilo Kanban),
diseñada con **Arquitectura Hexagonal (Puertos y Adaptadores)**, **Código
Limpio** y **principios SOLID**, para la actividad *"Diseñar Aplicación
Moderna Orientado a la Web"*.

- **Backend:** Django 6 + Django REST Framework + JWT (SimpleJWT)
- **Frontend:** Angular 22 (standalone components, signals)
- **Base de datos:** PostgreSQL (vía Docker en local; Neon en producción)

**Demo en vivo:** https://gestor-tareas-hexagonal.vercel.app (frontend y backend
desplegados juntos en Vercel como *Services*, con PostgreSQL en Neon).

Para la explicación detallada de la arquitectura, los principios SOLID
aplicados (con referencias a archivo/línea), el código limpio y la
evidencia de refactorización, ver **[docs/ARQUITECTURA.md](docs/ARQUITECTURA.md)**.

## Estructura del repositorio

```
.
├── backend/            Django + DRF (arquitectura hexagonal)
│   └── apps/
│       ├── tasks/       Bounded context principal (dominio del problema)
│       │   ├── domain/          entidades, value objects, puertos (interfaces)
│       │   ├── application/     casos de uso (orquestan el dominio vía puertos)
│       │   ├── infrastructure/  adaptadores: Django ORM, DRF, notificaciones
│       │   └── container.py     composition root (ata puertos a adaptadores)
│       └── users/        Autenticación (infraestructura de soporte)
├── frontend/            Angular (mismo patrón puerto/adaptador vía DI)
│   └── src/app/
│       ├── core/ports/        contratos abstractos (ProjectGateway, TaskGateway)
│       ├── core/adapters/     implementación HTTP de esos contratos
│       └── features/          componentes (login, registro, proyectos, tablero)
├── docker-compose.yml   PostgreSQL para desarrollo local
└── docs/ARQUITECTURA.md Documento de arquitectura y decisiones de diseño
```

## Cómo ejecutar

### 1. Base de datos (PostgreSQL)

```bash
docker compose up -d
```

Esto levanta Postgres en `localhost:5432` con las credenciales por
defecto (`taskflow`/`taskflow`/`taskflow`), que coinciden con
`backend/.env.example`.

### 2. Backend (Django)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env        # ajustar si es necesario
python manage.py migrate
python manage.py createsuperuser   # opcional, para /admin/
python manage.py runserver
```

La API queda disponible en `http://localhost:8000/api/`.

> Para probar rápido sin Docker/Postgres: `USE_SQLITE=True python manage.py migrate && USE_SQLITE=True python manage.py runserver`.

### 3. Frontend (Angular)

```bash
cd frontend
pnpm install   # o: npm install
pnpm exec ng serve   # o: npx ng serve
```

La aplicación queda disponible en `http://localhost:4200`, configurada
para consumir la API en `http://localhost:8000/api` (ver
`src/environments/environment.ts`).

### 4. Pruebas

```bash
# Backend: capa de dominio y casos de uso (sin base de datos)
cd backend && .venv/bin/python -m pytest apps/tasks/tests -q

# Frontend
cd frontend && pnpm exec ng test --watch=false
```

## Flujo funcional cubierto

1. Registro e inicio de sesión (JWT).
2. Crear/listar/eliminar proyectos.
3. Crear tareas dentro de un proyecto.
4. Mover una tarea por su ciclo de vida (`TODO → IN_PROGRESS → DONE →
   ARCHIVED`), con las transiciones inválidas rechazadas por el
   dominio (p. ej. `TODO → DONE` directo).
5. Notificación (actualmente por consola/log) al completar una tarea.

El flujo fue verificado de extremo a extremo (API con `curl` y UI en
navegador) durante el desarrollo, tanto en local como contra el
despliegue de producción en Vercel.

## Despliegue (Vercel)

El proyecto está desplegado en **https://gestor-tareas-hexagonal.vercel.app**
usando [Vercel Services](https://vercel.com/docs/services): frontend
(Angular) y backend (Django, como función Python servida desde
`backend/config/wsgi.py`) se despliegan juntos bajo un mismo dominio,
definidos en `vercel.json`. Las rutas `/api/*` y `/admin/*` se enrutan
al backend; el resto, a la SPA de Angular — por eso el frontend de
producción llama a la API con una ruta relativa (`/api`, ver
`frontend/src/environments/environment.prod.ts`) y no necesita CORS.

La base de datos en producción es PostgreSQL servido por
[Neon](https://neon.tech), provisionado a través del Marketplace de
Vercel (variable `DATABASE_URL`, con prioridad sobre las variables
`POSTGRES_*` discretas que usa `docker-compose.yml` en local; ver
`backend/config/settings.py`).
