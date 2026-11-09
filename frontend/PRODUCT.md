# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary audience: an academic evaluator (university professor) and anyone who
opens the deployed demo to see the app working. Secondary: anyone trying it
as if it were a real small-team task manager — the app should hold up to
that scrutiny even though it is not sold commercially.

## Product Purpose

TaskFlow is a Kanban-style task/project manager built to demonstrate a
hexagonal-architecture implementation (Django backend, Angular frontend) for
a university software-architecture assignment. A user registers, creates
projects, adds tasks to a project, and moves each task through its lifecycle
(TODO → IN_PROGRESS → DONE → ARCHIVED).

## Positioning

Not a commercial product with a market differentiator. Its standout quality
is execution: a working, persisted, authenticated app whose visual design is
as deliberate and polished as its backend architecture — proof the same
engineering care extends to the UI.

## Operating Context

Used in a desktop or mobile browser. JWT-based auth (register/login).
Core workflows: register → log in → create a project → open its board →
add tasks → move tasks across TODO/IN_PROGRESS/DONE/ARCHIVED → sign out.
A user may have several projects open across sessions.

## Capabilities and Constraints

- Angular 22 (standalone components, signals, Reactive Forms) talking to a
  Django REST API under `/api` (JWT auth, same-origin in production).
- All existing functionality must keep working: register, login, create/
  delete project, create/delete task, change task status (server enforces
  legal transitions), sign out.
- Full creative freedom on visual design, UI copy, and branding/name — the
  user explicitly waived any constraint here ("que sea bonito").

## Brand Commitments

Visual direction: a clean, conventional modern SaaS look in the register of
ClickUp — light surface, white rounded cards with soft shadows, a single
purple accent, colored status pills, system sans throughout. The user
explicitly asked for this standing exit over a bolder committed-world
direction (an airport split-flap departures board was built first and
replaced at the user's request: "que sea un estilo sencillo que sea tipo
clikup"). Treat this as the confirmed default for this project — skip the
direction-roll interview on future requests to this surface unless the user
asks to redo it.

## Evidence on Hand

No existing brand assets, logo, or screenshots to honor. The current
implementation (plain system-font forms and a bare 4-column board, see
`src/styles.css`) is evidence of the starting point only, not a world to
preserve — treat it as anti-reference for this redesign.

## Product Principles

1. Operate mode: this is a tool for completing a task, not a pitch — clarity
   and scanability outrank decoration.
2. Executed, not phoned in: the brand commitment above picks the
   conventional ClickUp-style register on purpose — within it, still hold a
   real craft bar (consistent spacing, real shadows, a genuine type scale,
   proper states), not a thin default.
3. Small, finishable scope: four screens (login, register, project list,
   Kanban board) done to a high finish beats more surface area done thinly.
4. Should read as portfolio-quality work in an academic submission —
   precise spacing, real hierarchy, a point of view.

## Accessibility & Inclusion

No project-specific requirement was established. Hold the normal bar:
sufficient color contrast, visible focus states, usable at mobile widths.
