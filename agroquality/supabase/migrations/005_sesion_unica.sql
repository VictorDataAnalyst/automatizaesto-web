-- =====================================================================
-- AgroQuality · 005 — Sesión única por cuenta
-- Guarda qué sesión de Supabase Auth es la "activa" de cada usuario.
-- El backend rechaza (409) las llamadas de cualquier otra sesión, y el
-- frontend pregunta "¿continuar aquí o en el otro dispositivo?".
-- SEGURO: solo un objeto nuevo (prefijo aq_). Idempotente.
-- Aplicar por SQL Editor ANTES de desplegar el código que la usa.
-- =====================================================================
create table if not exists aq_sesion_activa (
  user_id     uuid primary key references auth.users(id) on delete cascade,
  session_id  uuid not null,              -- claim "session_id" del JWT de Supabase
  dispositivo text,                       -- ej. "Chrome · Android" (solo para mostrar)
  visto_en    timestamptz not null default now(),
  creado_en   timestamptz not null default now()
);

-- Solo el backend (service key) la lee/escribe. Sin políticas = cerrada para anon/authenticated.
alter table aq_sesion_activa enable row level security;
