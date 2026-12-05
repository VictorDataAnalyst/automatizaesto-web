# AutomatizaEsto · Roadmap vivo

> Documento de trabajo. Marca con `[x]` lo que completes. Última revisión: 2026-12-05.
> Leyenda de prioridad: 🔴 urgente · 🟡 importante · 🟢 cuando toque.

---

## 0 · Ahora mismo (sin publicar)

- [x] ~~Push de Equipo mejorado y panel de proveedor~~ ✅ ya están en `main`.
- [ ] 🟡 Confirmar que el **service worker v3** está en `main` (no aparece en el historial con ese nombre).
- [ ] 🔴 **Sesión única: aplicar la migración `005_sesion_unica.sql`** en Supabase (SQL Editor),
      si aún no se hizo, y verificar que Render desplegó el merge del PR #4. Sin la tabla la app
      funciona, pero la sesión única queda apagada.
- [ ] 🔴 **Probar la sesión única con dos dispositivos reales**: laptop + celular con la misma cuenta →
      debe salir "¿continuar aquí o en el otro?"; al elegir "continuar aquí", el otro ve
      "Se abrió tu sesión en otro dispositivo".
- [ ] 🔴 **Corregir a Mariela a Gerente**: entrar a Equipo → elegir Marand → cambiar su rol de Dueño a Gerente.

---

## 1 · Operativo (depende de Victor · poco esfuerzo, alto impacto)

- [ ] 🔴 **Render fuera del plan free** (~USD 7/mes, plan Starter) o keep-alive.
      Es lo único que un cliente nota: ~50 s de arranque en frío. Antes de meter tráfico real.
- [ ] 🟡 **Correo de alertas**: variables en Render (Resend `RESEND_API_KEY`+`EMAIL_FROM`,
      o SMTP). Detalle en `agroquality/FASE0_PENDIENTES.md`.
- [ ] 🟢 Decidir regla para nuevos clientes: ¿primer usuario = "dueño" (actual) o "pendiente"?
- [x] ~~Aplicar migración 004 en Supabase~~ ✅ hecho.

---

## 2 · Producto Ae Quality (roadmap del Gantt)

- [x] ~~Fase 0: panel ejecutivo, motor de alertas, offline real~~ ✅ en producción.
- [x] ~~Trazabilidad de autoría (digitado_por / creado_por)~~ ✅
- [x] ~~Roles por empresa + panel de proveedor~~ ✅
- [x] ~~Fase 1 — AutomatizaEsto AI: resumen ejecutivo + chat analista~~ ✅ en `main`
      (con candado de seguridad: alcance, anti-inyección, anti-filtración, límites).
- [x] ~~Intro móvil con el lema~~ ✅ 2026-12-05 — bienvenida animada la 1.ª vez en cada
      celular ("La calidad no se promete. Se demuestra."); se quitó el panel cortado del login.
- [x] ~~Interior con la paleta de la landing~~ ✅ 2026-12-05 — carbón · esmeralda · niebla;
      gráfica de tendencia con escala ajustada; KPIs en 2 columnas en celular.
- [x] ~~Tema Claro / Oscuro / Auto~~ ✅ 2026-12-05 — claro por defecto; se guarda por dispositivo;
      el login y el reporte imprimible quedan siempre claros.
- [x] ~~Sesión única por cuenta~~ ✅ 2026-12-05 (PR #4) — tabla `aq_sesion_activa`; el servidor
      rechaza (409) la sesión desplazada; "continuar aquí" revoca las demás; la cola offline no se borra.
      Variables: `AQ_SESION_UNICA=0` la apaga · `AQ_SESION_INACTIVA_MIN` (15 por defecto).
- [ ] 🟢 **Validar con Marand el tiempo de inactividad** (15 min) de la sesión única y si el
      superadmin debe quedar exento.
- [ ] 🟢 **Reporte imprimible en paleta Ae** (hoy conserva los verdes antiguos).
- [ ] 🟢 **Fase 2 — Anomalías y causas**: cartas de control estadísticas + explicación.
- [ ] 🟢 **Fase 3 — Predicción de rechazos**: requiere módulo de arribos/reclamos
      (cerrar ciclo origen→destino) + ~8 semanas de datos antes de entrenar.
- [ ] 🟡 **WhatsApp Business API** (Meta): trámite de 2–4 semanas. Iniciar pronto si se quiere.

---

## 3 · Web institucional (QA final de la Fase 2)

- [ ] 🟡 **Auto-hospedar fuentes** Sora e Inter (quitar dependencia de Google Fonts).
- [ ] 🟡 **Lighthouse en producción** apuntando a >95 en las 4 métricas.
      *Pendiente de medir de verdad — hoy es intención, no hecho.*
- [ ] 🟢 **Auditoría de accesibilidad** completa (WCAG AA).
- [ ] 🟢 **Blog**: publicar los dos artículos "próximamente" o quitarlos.
- [x] ~~OG image rediseñada en identidad Ion~~ ✅
- [x] ~~301 de /servicios/* antiguos~~ ✅

---

## 4 · Credibilidad y marca (depende de Victor)

- [ ] 🟡 **Testimonios reales con nombre** y logos de clientes (con permiso).
      *Lo más valioso que falta: sube la conversión más que cualquier diseño.*
- [ ] 🟢 **Sesión de fotografía real** en planta (shot-list en `assets/img-ae/LEEME-FOTOGRAFIA.md`).
- [ ] 🟡 **Registrar la marca en INDECOPI** (AutomatizaEsto + productos Ae).
- [ ] 🟢 **Conectar redes** que falten (sistema listo; solo LinkedIn configurado en `assets/ae.js`).
- [ ] 🟢 **Actualizar LinkedIn de empresa** con nombre nuevo, logo y banner (`assets/marca-ae/`).

---

## 5 · Estratégico

- [ ] **Segundo cliente de pago de Ae Quality** antes de abrir un producto nuevo *(acordado)*.

---

## Prioridad sugerida (lo próximo, en orden)

1. Migración 005 + prueba de sesión única con dos dispositivos; corregir Mariela.
2. Render de pago — separa "demo" de "producto que un cliente usa".
3. Un testimonio real de Marand con nombre.
4. Fase 2 de IA (anomalías y causas) — siguiente salto de producto.
